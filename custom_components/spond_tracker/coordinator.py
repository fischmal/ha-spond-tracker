"""DataUpdateCoordinator for Spond Tracker."""

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any, cast

from aiohttp import ClientSession, DummyCookieJar
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.issue_registry import (
    IssueSeverity,
    async_create_issue,
    async_delete_issue,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from . import spond_client as spond_lib
from .api_errors import is_auth_error
from .const import (
    API_TIMEOUT_SECONDS,
    AUTH_FAILURE_THRESHOLD,
    CONF_ACCOUNTS,
    CONF_EVENT_WINDOW_DAYS,
    CONF_INCLUDE_UNINVITED,
    CONF_MEMBERS,
    CONF_NIGHT_END,
    CONF_NIGHT_POLL_INTERVAL,
    CONF_NIGHT_START,
    CONF_PASSWORD,
    CONF_POLL_INTERVAL,
    CONF_UNINVITED_HORIZON_DAYS,
    CONF_USERNAME,
    DEFAULT_EVENT_WINDOW_DAYS,
    DEFAULT_INCLUDE_UNINVITED,
    DEFAULT_NIGHT_END,
    DEFAULT_NIGHT_POLL_INTERVAL,
    DEFAULT_NIGHT_START,
    DEFAULT_POLL_INTERVAL,
    DEFAULT_UNINVITED_HORIZON_DAYS,
    DOMAIN,
    SNOOZE_STORAGE_KEY,
    SNOOZE_STORAGE_VERSION,
)
from .models import SpondConfigEntry
from .spond_helpers import (
    EventRecord,
    MemberRecord,
    RawRecord,
    TaskRecord,
    event_fingerprint,
    next_poll_minutes,
    parse_clock,
    process_raw_events,
)
from .spond_i18n import TRANSLATIONS_DIR, load_translations

_LOGGER = logging.getLogger(__name__)

# Spond returns roughly 20 events per account over 60 days with uninvited ones
# filtered out, and roughly 170 with them included. The ceiling sits well clear
# of both, because hitting it drops the far end of the window without a word.
# It is a safety net rather than a preference, so it stays a constant while the
# windows themselves are configurable.
MAX_EVENTS = 400
API_LOCK_TIMEOUT_SECONDS = 60


class ApiBusyError(HomeAssistantError):
    """The API lock could not be acquired within the waiting budget."""


@dataclass
class CoordinatorData:
    """Data returned by a single Spond poll."""

    events: dict[str, list[EventRecord]] = field(default_factory=dict)
    # canonical -> list of event dicts, sorted by start, all statuses included
    tasks: dict[str, list[TaskRecord]] = field(default_factory=dict)
    # canonical -> list of task dicts, sorted by start
    polled_at: datetime = field(default_factory=lambda: datetime.now(UTC))


class SpondDataUpdateCoordinator(DataUpdateCoordinator[CoordinatorData]):
    """Coordinator that polls one or more Spond accounts on a fixed interval."""

    def __init__(self, hass: HomeAssistant, entry: SpondConfigEntry) -> None:
        poll_minutes = entry.options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN} ({entry.entry_id})",
            update_interval=timedelta(minutes=poll_minutes),
        )
        self.entry = entry
        self._session: ClientSession | None = None
        self._api_lock = asyncio.Lock()
        self._tokens: dict[str, str] = {}
        self._closed = False
        self._previous_fingerprints: dict[str, dict[str, RawRecord]] = {}
        self.strings: dict[str, Any] = {}
        self._strings_lang: str = ""
        self._consecutive_failures: int = 0
        # Setup retries create a new coordinator; keep the counters per entry
        # until a complete poll or reauthentication resets them.
        self._auth_failures: dict[str, int] = hass.data.setdefault(
            f"{DOMAIN}_auth_failures", {}
        ).setdefault(entry.entry_id, {})
        self._snooze_store: Store[dict[str, str]] = Store(
            hass, SNOOZE_STORAGE_VERSION, f"{SNOOZE_STORAGE_KEY}.{entry.entry_id}"
        )
        # canonical|task_uid_key -> ISO timestamp until which the task is hushed
        self.snoozed: dict[str, str] = {}

    @asynccontextmanager
    async def _api_operation(self) -> AsyncIterator[None]:
        """Bound lock waiting separately from the network operation."""
        try:
            async with asyncio.timeout(API_LOCK_TIMEOUT_SECONDS):
                await self._api_lock.acquire()
        except TimeoutError:
            raise ApiBusyError(
                "Spond Tracker is busy; try again later",
                translation_domain=DOMAIN,
                translation_key="api_busy",
            ) from None
        try:
            async with asyncio.timeout(API_TIMEOUT_SECONDS):
                yield
        finally:
            self._api_lock.release()

    def _get_session(self) -> ClientSession:
        """Create an entry-local session using HA's shared transport pool."""
        if self._closed:
            raise HomeAssistantError(
                "Spond integration is unloading",
                translation_domain=DOMAIN,
                translation_key="unloading",
            )
        if self._session is None or self._session.closed:
            self._session = async_create_clientsession(
                self.hass, cookie_jar=DummyCookieJar(), connector_owner=False
            )
        return self._session

    def _client(self, account: dict[str, str]) -> spond_lib.Spond:
        if self._closed:
            raise HomeAssistantError(
                "Spond integration is unloading",
                translation_domain=DOMAIN,
                translation_key="unloading",
            )
        return spond_lib.Spond(
            username=account[CONF_USERNAME],
            password=account[CONF_PASSWORD],
            session_factory=self._get_session,
            token=self._tokens.get(account[CONF_USERNAME]),
        )

    def _remember_token(self, username: str, client: spond_lib.Spond) -> None:
        if isinstance(client.token, str) and client.token:
            self._tokens[username] = client.token
        else:
            self._tokens.pop(username, None)

    async def async_shutdown(self) -> None:
        """Stop refreshes, drain API operations and detach the borrowed transport."""
        self._closed = True
        await super().async_shutdown()
        async with self._api_lock:
            self._tokens.clear()
            if self._session is not None:
                self._session.detach()
                self._session = None

    @callback
    def _async_refresh_finished(self) -> None:
        """Publish diagnostic transitions even between consecutive failed polls."""
        if not self.last_update_success:
            self.async_update_listeners()

    @property
    def language(self) -> str:
        return self.hass.config.language

    async def _load_strings(self) -> None:
        lang = self.language
        if lang != self._strings_lang:
            strings, _resolved = await self.hass.async_add_executor_job(
                load_translations, TRANSLATIONS_DIR, lang
            )
            self.strings = strings
            self._strings_lang = lang

    def _get_accounts(self) -> list[dict[str, str]]:
        return cast(list[dict[str, str]], self.entry.data.get(CONF_ACCOUNTS, []))

    def _apply_poll_interval(self) -> None:
        """Pick the interval for the next poll from the time of day.

        DataUpdateCoordinator reads `update_interval` when it schedules the next
        refresh, which happens after this one finishes, so setting it here takes
        effect from the next tick onwards.
        """
        options = self.entry.options
        day = options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL)
        night = options.get(CONF_NIGHT_POLL_INTERVAL, DEFAULT_NIGHT_POLL_INTERVAL)
        minutes = next_poll_minutes(
            dt_util.now(),
            day,
            night,
            parse_clock(options.get(CONF_NIGHT_START), DEFAULT_NIGHT_START),
            parse_clock(options.get(CONF_NIGHT_END), DEFAULT_NIGHT_END),
        )
        if self.update_interval != timedelta(minutes=minutes):
            _LOGGER.debug("Spond: next poll in %d minutes", minutes)
        self.update_interval = timedelta(minutes=minutes)

    async def _async_update_data(self) -> CoordinatorData:
        self._apply_poll_interval()
        await self._load_strings()
        tracked_members: list[MemberRecord] = self.entry.data.get(CONF_MEMBERS, [])
        canonical_names = {m["canonical"] for m in tracked_members}

        events_per_member: dict[str, list[EventRecord]] = {
            m["canonical"]: [] for m in tracked_members
        }
        tasks_per_member: dict[str, dict[str, TaskRecord]] = {
            m["canonical"]: {} for m in tracked_members
        }
        # seen_uids deduplicates events that appear in multiple accounts for the same member
        seen_uids: dict[str, set[str]] = {m["canonical"]: set() for m in tracked_members}

        window_days = self.entry.options.get(CONF_EVENT_WINDOW_DAYS, DEFAULT_EVENT_WINDOW_DAYS)
        include_uninvited = self.entry.options.get(
            CONF_INCLUDE_UNINVITED, DEFAULT_INCLUDE_UNINVITED
        )
        # Never reach further for uninvited events than for confirmed ones: that
        # would put provisional events on dates where no confirmed event can
        # appear at all.
        uninvited_days = min(
            self.entry.options.get(CONF_UNINVITED_HORIZON_DAYS, DEFAULT_UNINVITED_HORIZON_DAYS),
            window_days,
        )

        # Confirmed events are few and cheap, so they get the full window. The
        # uninvited ones are the bulk of the payload and the least useful far
        # out, so they get a shorter one. With the option off this stays a
        # single request, exactly as before.
        fetches: list[tuple[str, int, bool]] = [("confirmed", window_days, False)]
        if include_uninvited:
            fetches.append(("uninvited", uninvited_days, True))

        accounts = self._get_accounts()
        successful_accounts = 0
        response_ids: dict[tuple[str, str], dict[str, str]] = {}
        collisions: set[tuple[str, str]] = set()
        reauth_required = False
        incomplete = False
        retry_after = 0.0

        for account_number, acc in enumerate(accounts, start=1):
            acc_username = acc[CONF_USERNAME]
            try:
                async with self._api_operation():
                    s = self._client(acc)
                    try:
                        now_utc = datetime.now(UTC)
                        batches: list[list[RawRecord]] = []
                        for label, days, scheduled in fetches:
                            raw_events = await s.get_events(
                                min_end=now_utc,
                                max_end=now_utc + timedelta(days=days),
                                max_events=MAX_EVENTS,
                                # Off by default in the library "for performance
                                # reasons", which quietly hides every event whose
                                # invitation has not been sent — most of a season.
                                include_scheduled=scheduled,
                            )
                            if not isinstance(raw_events, list) or not all(
                                isinstance(event, dict) and event.get("id") for event in raw_events
                            ):
                                raise ValueError("Invalid Spond event response structure")
                            _LOGGER.debug(
                                "Spond account %d: %s fetch over %d days returned %d events",
                                account_number,
                                label,
                                days,
                                len(raw_events),
                            )
                            if len(raw_events) >= MAX_EVENTS:
                                incomplete = True
                                _LOGGER.log(
                                    logging.WARNING if self.last_update_success else logging.DEBUG,
                                    "Spond account %d: the %s fetch hit the %d-event ceiling; "
                                    "snapshot rejected. Shorten the %d-day window in options.",
                                    account_number,
                                    label,
                                    MAX_EVENTS,
                                    days,
                                )
                            batches.append(raw_events)
                    finally:
                        self._remember_token(acc_username, s)
                # seen_uids dedupes the overlap between the two fetches, exactly as
                # it already dedupes an event shared by two accounts.
                for raw_events in batches:
                    process_raw_events(
                        raw_events,
                        canonical_names,
                        seen_uids,
                        events_per_member,
                        tasks_per_member,
                        account=acc_username,
                        now=now_utc,
                        response_ids=response_ids,
                        collisions=collisions,
                    )
                successful_accounts += 1
                self._auth_failures.pop(acc_username, None)
            except Exception as exc:
                if isinstance(exc, spond_lib.SpondHTTPError) and exc.retry_after:
                    retry_after = max(retry_after, exc.retry_after)
                auth_failed = is_auth_error(exc)
                if auth_failed:
                    count = self._auth_failures.get(acc_username, 0) + 1
                    self._auth_failures[acc_username] = count
                    reauth_required |= count >= AUTH_FAILURE_THRESHOLD
                else:
                    self._auth_failures.pop(acc_username, None)
                _LOGGER.debug(
                    "Spond account %d: %s (%s)",
                    account_number,
                    "authentication failed" if auth_failed else "fetch failed",
                    type(exc).__name__,
                )
                continue

        limit_issue = f"fetch_limit_{self.entry.entry_id}"
        if incomplete:
            async_create_issue(
                self.hass,
                DOMAIN,
                limit_issue,
                is_fixable=False,
                severity=IssueSeverity.WARNING,
                translation_key="fetch_limit",
            )
        if not accounts or successful_accounts != len(accounts) or incomplete:
            if reauth_required:
                self._auth_failures.clear()
                raise ConfigEntryAuthFailed(
                    "Repeated authentication failures for a Spond account",
                    translation_domain=DOMAIN,
                    translation_key="auth_failed",
                )
            self._consecutive_failures += 1
            if self._consecutive_failures >= 3 and not incomplete:
                async_create_issue(
                    self.hass,
                    DOMAIN,
                    f"cannot_connect_{self.entry.entry_id}",
                    is_fixable=False,
                    severity=IssueSeverity.WARNING,
                    translation_key="cannot_connect",
                )
            raise UpdateFailed(
                "Complete Spond snapshot unavailable; previous data retained",
                translation_domain=DOMAIN,
                translation_key="snapshot_unavailable",
                retry_after=max(
                    retry_after,
                    self.update_interval.total_seconds() if self.update_interval else 0.0,
                )
                if retry_after
                else None,
            )

        collision_issue = f"member_name_collision_{self.entry.entry_id}"
        if collisions:
            async_create_issue(
                self.hass,
                DOMAIN,
                collision_issue,
                is_fixable=False,
                severity=IssueSeverity.WARNING,
                translation_key="member_name_collision",
            )
        else:
            async_delete_issue(self.hass, DOMAIN, collision_issue)

        self._consecutive_failures = 0
        async_delete_issue(self.hass, DOMAIN, limit_issue)
        async_delete_issue(self.hass, DOMAIN, f"cannot_connect_{self.entry.entry_id}")

        # Sort by start time
        for canonical in events_per_member:
            events_per_member[canonical].sort(key=lambda e: e.get("start") or "")

        tasks_data: dict[str, list[TaskRecord]] = {
            canonical: sorted(task_dict.values(), key=lambda t: t.get("start") or "")
            for canonical, task_dict in tasks_per_member.items()
        }
        self._apply_snoozes(tasks_data)

        # Change detection: fire HA bus events for diffs since last poll
        for mem_cfg in tracked_members:
            canonical = mem_cfg["canonical"]
            evs = events_per_member[canonical]
            current_fp = {e["uid"]: event_fingerprint(e) for e in evs}
            current_full = {e["uid"]: e for e in evs}
            prev = self._previous_fingerprints.get(canonical, {})

            if canonical in self._previous_fingerprints:
                for uid in set(current_fp) - set(prev):
                    e = current_full[uid]
                    self.hass.bus.async_fire(
                        "spond_event_added",
                        {
                            "member": canonical,
                            "title": e.get("title"),
                            "start": e.get("start"),
                            "location": e.get("location"),
                            "status": e.get("status"),
                            "uid": uid,
                        },
                    )
                for uid in set(prev) - set(current_fp):
                    self.hass.bus.async_fire(
                        "spond_event_removed",
                        {
                            "member": canonical,
                            "title": prev[uid].get("title"),
                            "start": prev[uid].get("start"),
                            "uid": uid,
                            # Absence cannot distinguish deletion, window expiry,
                            # or a change in membership/filtering.
                            "reason": "snapshot_missing",
                        },
                    )
                for uid in set(current_fp) & set(prev):
                    if current_fp[uid] != prev[uid]:
                        e = current_full[uid]
                        changed_fields = [
                            k for k in current_fp[uid] if current_fp[uid].get(k) != prev[uid].get(k)
                        ]
                        self.hass.bus.async_fire(
                            "spond_event_changed",
                            {
                                "member": canonical,
                                "title": e.get("title"),
                                "start": e.get("start"),
                                "status": e.get("status"),
                                "changed_fields": changed_fields,
                                "uid": uid,
                            },
                        )
                        if (
                            current_fp[uid].get("status") == "cancelled"
                            and prev[uid].get("status") != "cancelled"
                        ):
                            self.hass.bus.async_fire(
                                "spond_event_cancelled",
                                {
                                    "member": canonical,
                                    "title": e.get("title"),
                                    "start": e.get("start"),
                                    "location": e.get("location"),
                                    "uid": uid,
                                },
                            )
                        prev_tasks = set(prev[uid].get("my_tasks") or ())
                        cur_tasks = set(current_fp[uid].get("my_tasks") or ())
                        task_states = {
                            t.get("name"): t.get("status")
                            for t in (e.get("my_tasks") or [])
                            if isinstance(t, dict)
                        }
                        for task in cur_tasks - prev_tasks:
                            self.hass.bus.async_fire(
                                "spond_task_assigned",
                                {
                                    "member": canonical,
                                    "title": e.get("title"),
                                    "start": e.get("start"),
                                    "task": task,
                                    "status": task_states.get(task),
                                    "uid": uid,
                                },
                            )

            self._previous_fingerprints[canonical] = current_fp

        _LOGGER.debug(
            "Spond poll complete: %s",
            [len(evs) for evs in events_per_member.values()],
        )
        return CoordinatorData(
            events=events_per_member,
            tasks=tasks_data,
            polled_at=datetime.now(UTC),
        )

    # ── Snoozing ─────────────────────────────────────────────────────────────

    async def async_load_snoozes(self) -> None:
        """Restore snoozes from disk. Call before the first refresh."""
        stored = await self._snooze_store.async_load()
        if stored is None:
            # Keep the legacy store intact so every existing entry can migrate.
            legacy: Store[dict[str, str]] = Store(
                self.hass, SNOOZE_STORAGE_VERSION, SNOOZE_STORAGE_KEY
            )
            stored = await legacy.async_load()
            self.snoozed = dict(stored) if isinstance(stored, dict) else {}
            await self._snooze_store.async_save(self.snoozed)
        else:
            self.snoozed = dict(stored) if isinstance(stored, dict) else {}

    def _apply_snoozes(self, tasks_data: dict[str, list[TaskRecord]]) -> None:
        """Stamp `snoozed_until` on tasks and forget snoozes that have run out.

        A snooze that has expired, or whose task has disappeared from Spond, is
        dropped so the store cannot grow without bound.
        """
        now = dt_util.utcnow()
        kept: dict[str, str] = {}
        for canonical, tasks in tasks_data.items():
            for task in tasks:
                uid = task["task_uid_key"]
                key = f"{canonical}|{uid}"
                # Legacy snoozes applied to all members sharing a task. Copy
                # that behavior once, then keep each member independent.
                until = self.snoozed.get(key, self.snoozed.get(uid))
                parsed = dt_util.parse_datetime(until) if isinstance(until, str) else None
                if until is not None and parsed and parsed.tzinfo is not None and parsed > now:
                    kept[key] = until
                task["snoozed_until"] = kept.get(key)

        if kept != self.snoozed:
            self.snoozed = kept
            self._snooze_store.async_delay_save(lambda: self.snoozed, 1)

    async def async_snooze_task(self, canonical: str, task_uid: str, until: datetime) -> None:
        """Hush one task until `until`; a time in the past clears the snooze."""
        self._find_task(canonical, task_uid)  # raises if unknown
        key = f"{canonical}|{task_uid}"
        if until <= dt_util.utcnow():
            self.snoozed.pop(key, None)
        else:
            self.snoozed[key] = until.isoformat()
        await self._snooze_store.async_save(self.snoozed)
        await self.async_request_refresh()

    # ── Responding ───────────────────────────────────────────────────────────

    def _find_task(self, canonical: str, task_uid: str) -> TaskRecord:
        """Look up one tracked task, or explain what is available instead."""
        tasks = (self.data.tasks.get(canonical, []) if self.data else []) or []
        for task in tasks:
            if task["task_uid_key"] == task_uid:
                return task
        raise HomeAssistantError(
            "No matching Spond task; refresh and select the task again.",
            translation_domain=DOMAIN,
            translation_key="unknown_task",
        )

    async def async_respond_to_task(self, canonical: str, task_uid: str, accepted: bool) -> None:
        """Accept or decline a task in Spond, then refresh.

        The response has to be sent through the same account the task was seen
        on: assignment ids are scoped to that account's view of the event.
        """
        if not self.last_update_success:
            raise HomeAssistantError(
                "Spond data is unavailable; refresh before answering a task",
                translation_domain=DOMAIN,
                translation_key="data_unavailable",
            )
        task = self._find_task(canonical, task_uid)
        account = task.get("account")
        acc = next(
            (a for a in self._get_accounts() if a[CONF_USERNAME] == account),
            None,
        )
        if acc is None or not task.get("task_id") or not task.get("member_id"):
            raise HomeAssistantError(
                "Task cannot be answered: required account or assignment information is missing.",
                translation_domain=DOMAIN,
                translation_key="missing_assignment",
            )

        try:
            async with self._api_operation():
                if not self.last_update_success or self._find_task(canonical, task_uid) != task:
                    raise HomeAssistantError(
                        "Spond task changed; refresh before answering",
                        translation_domain=DOMAIN,
                        translation_key="task_changed",
                    )
                s = self._client(acc)
                try:
                    await s.login()
                    url = (
                        f"{s.api_url}sponds/{task['event_uid']}"
                        f"/tasks/{task['task_id']}/assignments/{task['member_id']}"
                    )
                    async with s.clientsession.put(
                        url,
                        headers=s.auth_headers,
                        json={"accepted": accepted},
                        allow_redirects=False,
                    ) as r:
                        if not 200 <= r.status < 300:
                            if r.status in (401, 403):
                                s.token = None
                            raise HomeAssistantError(
                                f"Spond rejected the task response (HTTP {r.status})",
                                translation_domain=DOMAIN,
                                translation_key="response_rejected",
                                translation_placeholders={"status": str(r.status)},
                            )
                finally:
                    self._remember_token(acc[CONF_USERNAME], s)
        except HomeAssistantError:
            raise
        except Exception as err:
            raise HomeAssistantError(
                f"Could not reach Spond to answer the task ({type(err).__name__})",
                translation_domain=DOMAIN,
                translation_key="response_failed",
            ) from None

        _LOGGER.info(
            "Spond task response set to %s",
            "accepted" if accepted else "declined",
        )
        # Answering settles the question, so any snooze on it is moot.
        key = f"{canonical}|{task_uid}"
        if self.snoozed.pop(key, None) is not None:
            await self._snooze_store.async_save(self.snoozed)
        await self.async_request_refresh()

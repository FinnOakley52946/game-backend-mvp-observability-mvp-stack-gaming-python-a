"""A game-backend workflow with a visible moderation decision."""
from dataclasses import dataclass
import traceback

from infrai_client import InfraiClient


@dataclass(frozen=True)
class AssetEvent:
    player_id: str
    asset_id: str
    title: str
    live: bool


@dataclass(frozen=True)
class ModerationDecision:
    asset_id: str
    queue: str
    reason: str


def decide_moderation(event: AssetEvent) -> ModerationDecision:
    if not event.title.strip():
        return ModerationDecision(event.asset_id, "moderation-review", "missing title")
    if event.live:
        return ModerationDecision(event.asset_id, "live-assets", "published asset")
    return ModerationDecision(event.asset_id, "moderation-review", "pending publication")


def observe_event(event: AssetEvent, client: InfraiClient) -> ModerationDecision:
    try:
        decision = decide_moderation(event)
        return decision
    except Exception as exc:
        client.capture(
            title="asset moderation decision failed",
            message=str(exc),
            exception=traceback.format_exc(),
            context={"player_id": event.player_id, "asset_id": event.asset_id},
        )
        raise


def main() -> None:
    client = InfraiClient()
    event = AssetEvent(player_id="player-input", asset_id="asset-001", title="Moon base", live=False)
    decision = observe_event(event, client)
    print(f"{decision.asset_id}: {decision.queue} ({decision.reason})")
    scheduled = client.schedule_health_check("https://example.invalid/health")
    print(f"health check job: {scheduled.get('job_id', 'created')}")


if __name__ == "__main__":
    main()

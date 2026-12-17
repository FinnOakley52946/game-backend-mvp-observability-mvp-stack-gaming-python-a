from game_observability import AssetEvent, decide_moderation


def test_unpublished_asset_enters_moderation_queue():
    decision = decide_moderation(AssetEvent("player-7", "asset-7", "Moon base", False))
    assert decision.queue == "moderation-review"
    assert decision.reason == "pending publication"

"""Effect taxonomy and seed registry for known async callables."""

# Effect categories:
#   io          — file system, database reads/writes
#   network     — HTTP, DNS, sockets, remote calls
#   timing      — sleep, timeouts, deliberate delays
#   concurrency — task spawning, synchronization primitives (locks, events)
#   opaque      — can't resolve statically; needs an explicit annotation

EFFECT_TYPES = frozenset({"io", "network", "timing", "concurrency", "opaque"})

# Seed registry: maps fully-qualified callable names to their effect label.
# This is the ground truth the inference engine trusts before it tries to
# walk call graphs or consult override annotations.
KNOWN_EFFECTS: dict[str, str] = {
    # timing
    "asyncio.sleep": "timing",
    "asyncio.wait_for": "timing",
    # concurrency
    "asyncio.gather": "concurrency",
    "asyncio.wait": "concurrency",
    "asyncio.create_task": "concurrency",
    "asyncio.TaskGroup.create_task": "concurrency",
    # network (aiohttp as representative)
    "aiohttp.ClientSession.get": "network",
    "aiohttp.ClientSession.post": "network",
    "aiohttp.ClientSession.put": "network",
    "aiohttp.ClientSession.delete": "network",
    # io — files
    "aiofiles.open": "io",
    # io — mongo via motor
    "motor.AsyncIOMotorCollection.find_one": "io",
    "motor.AsyncIOMotorCollection.find": "io",
    "motor.AsyncIOMotorCollection.insert_one": "io",
    "motor.AsyncIOMotorCollection.insert_many": "io",
    "motor.AsyncIOMotorCollection.delete_one": "io",
    "motor.AsyncIOMotorCollection.update_one": "io",
}

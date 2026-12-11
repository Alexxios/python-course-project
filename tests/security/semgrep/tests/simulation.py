"""Non-security randomness must stay outside the token rule scope."""

import random

# ok: no-insecure-token-randomness
random.choice(["a", "b"])

"""Names and versions; imports nothing, so the config flow loads quickly."""
DOMAIN = "pitterpatter_calibration"

# The integration this one adds to, and the oldest release and the interface versions (its api.py) it works with.
PARENT = "pitterpatter"
PARENT_NAME = "PitterPatter"
PARENT_URL = "https://github.com/davidcoulson/pitterpatter"
MIN_PITTERPATTER = "2026.12.25.3"
INTERFACES = (1,)
# The identifier of the core's own device, which the binary sensor sits on.
CORE_DEVICE = ("pitterpatter", "pitterpatter_system")
# The binary sensor and the store keep the names they have in the core.
ENTITY_ID = "binary_sensor.pitterpatter_calibrating"
UNIQUE_ID = "pitterpatter_calibrating"
STORE_KEY = "pitterpatter_calibration_state"

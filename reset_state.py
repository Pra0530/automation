import json
import config

if config.STATE_FILE.exists():
    with open(config.STATE_FILE, "r") as f:
        state = json.load(f)
    state['current_index'] -= 4
    if state['current_index'] < 0: state['current_index'] = 0
    with open(config.STATE_FILE, "w") as f:
        json.dump(state, f)

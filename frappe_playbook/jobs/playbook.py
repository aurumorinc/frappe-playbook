import time

import frappe
import redis


def get_raw_redis():
	redis_url = frappe.conf.get("redis_cache") or "redis://localhost:13000"
	return redis.Redis.from_url(redis_url)


def update_playbook_rate_limit(playbook_doc) -> None:
	"""Sync rate limit fields for a single playbook document to Redis key fs:playbook:<name>:config."""
	if isinstance(playbook_doc, str):
		playbook_doc = frappe.get_doc("Playbook", playbook_doc)

	key = f"fs:playbook:{playbook_doc.name}:config"
	r = get_raw_redis()
	r.delete(key)

	if not getattr(playbook_doc, "enabled", True):
		return

	limits = {}
	if getattr(playbook_doc, "rate_limit_per_second", None):
		limits["rate_limit_per_second"] = str(playbook_doc.rate_limit_per_second)
	if getattr(playbook_doc, "rate_limit_per_minute", None):
		limits["rate_limit_per_minute"] = str(playbook_doc.rate_limit_per_minute)
	if getattr(playbook_doc, "rate_limit_per_hour", None):
		limits["rate_limit_per_hour"] = str(playbook_doc.rate_limit_per_hour)
	if getattr(playbook_doc, "rate_limit_per_day", None):
		limits["rate_limit_per_day"] = str(playbook_doc.rate_limit_per_day)

	if limits:
		r.hset(key, mapping=limits)


def create_playbook_rate_limit(playbook_doc) -> None:
	"""Alias for update_playbook_rate_limit."""
	update_playbook_rate_limit(playbook_doc)


def update_all_playbook_rate_limits() -> None:
	"""Rehydrate Redis rate limit configs for all active playbooks."""
	playbooks = frappe.get_all(
		"Playbook",
		filters={"enabled": 1},
		fields=[
			"name",
			"rate_limit_per_second",
			"rate_limit_per_minute",
			"rate_limit_per_hour",
			"rate_limit_per_day",
			"enabled",
		],
	)
	for pb in playbooks:
		update_playbook_rate_limit(pb)


def clear_playbook_rate_limit(playbook_name: str) -> None:
	"""Clear Redis rate limit config for a playbook."""
	key = f"fs:playbook:{playbook_name}:config"
	r = get_raw_redis()
	r.delete(key)


def get_playbook_rate_limit(playbook_name: str) -> float:
	"""Evaluates Redis sliding window counters against fs:playbook:<playbook_name>:config.

	Returns:
	    delay_until (float): 0.0 if within rate limits, or timestamp when execution is allowed.
	"""
	key = f"fs:playbook:{playbook_name}:config"
	r = get_raw_redis()

	if not r.exists(key):
		if frappe.db.exists("Playbook", playbook_name):
			pb = frappe.db.get_value(
				"Playbook",
				playbook_name,
				[
					"name",
					"rate_limit_per_second",
					"rate_limit_per_minute",
					"rate_limit_per_hour",
					"rate_limit_per_day",
					"enabled",
				],
				as_dict=True,
			)
			if pb and pb.enabled:
				update_playbook_rate_limit(pb)

	lua_script = """
    local method = KEYS[1]
    local current_time = tonumber(ARGV[1])

    local config_key = "fs:playbook:" .. method .. ":config"
    local limits = redis.call('HGETALL', config_key)

    if #limits == 0 then
        return 0
    end

    local config = {}
    for i=1, #limits, 2 do
        config[limits[i]] = tonumber(limits[i+1])
    end

    local keys = {
        sec = "fs:playbook:" .. method .. ":rate:1s",
        min = "fs:playbook:" .. method .. ":rate:1m",
        hour = "fs:playbook:" .. method .. ":rate:1h",
        day = "fs:playbook:" .. method .. ":rate:1d"
    }

    local windows = {
        sec = 1,
        min = 60,
        hour = 3600,
        day = 86400
    }

    if config['rate_limit_per_second'] and config['rate_limit_per_second'] > 0 and tonumber(redis.call('GET', keys.sec) or 0) >= config['rate_limit_per_second'] then
        return current_time + windows.sec
    end
    if config['rate_limit_per_minute'] and config['rate_limit_per_minute'] > 0 and tonumber(redis.call('GET', keys.min) or 0) >= config['rate_limit_per_minute'] then
        return current_time + windows.min
    end
    if config['rate_limit_per_hour'] and config['rate_limit_per_hour'] > 0 and tonumber(redis.call('GET', keys.hour) or 0) >= config['rate_limit_per_hour'] then
        return current_time + windows.hour
    end
    if config['rate_limit_per_day'] and config['rate_limit_per_day'] > 0 and tonumber(redis.call('GET', keys.day) or 0) >= config['rate_limit_per_day'] then
        return current_time + windows.day
    end

    if config['rate_limit_per_second'] and config['rate_limit_per_second'] > 0 then
        local count = redis.call('INCR', keys.sec)
        if count == 1 then redis.call('EXPIRE', keys.sec, windows.sec) end
    end
    if config['rate_limit_per_minute'] and config['rate_limit_per_minute'] > 0 then
        local count = redis.call('INCR', keys.min)
        if count == 1 then redis.call('EXPIRE', keys.min, windows.min) end
    end
    if config['rate_limit_per_hour'] and config['rate_limit_per_hour'] > 0 then
        local count = redis.call('INCR', keys.hour)
        if count == 1 then redis.call('EXPIRE', keys.hour, windows.hour) end
    end
    if config['rate_limit_per_day'] and config['rate_limit_per_day'] > 0 then
        local count = redis.call('INCR', keys.day)
        if count == 1 then redis.call('EXPIRE', keys.day, windows.day) end
    end

    return 0
    """
	try:
		delay_until = r.eval(lua_script, 1, playbook_name, time.time())
		return float(delay_until or 0)
	except Exception as e:
		frappe.log_error(
			f"Error evaluating playbook rate limit for {playbook_name}: {e}",
			"Playbook Rate Limit Error",
		)
		return 0.0

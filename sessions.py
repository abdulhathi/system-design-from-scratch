import redis

store = redis.Redis(host='127.0.0.1', port=6379, decode_responses=True)

def save(sid: str, user: str):
	store.set(f"session:{sid}", user, ex=1800)

def user_of(sid: str):
	return store.getex(f"session:{sid}", ex=1800)

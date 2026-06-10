from datetime import datetime
import time

def parse_to_timestamp(time_str):
    now = datetime.now()
    ts = str(time_str).strip()
    
    if 'T' in ts:
        try:
            return datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp()
        except Exception as e:
            print("iso error:", e)
            pass
            
    if ':' in ts and '-' not in ts:
        parts = ts.split(':')
        try:
            if len(parts) == 3:
                return now.replace(hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]), microsecond=0).timestamp()
            elif len(parts) == 2:
                return now.replace(hour=int(parts[0]), minute=int(parts[1]), second=0, microsecond=0).timestamp()
        except:
            pass
            
    if '/' in ts or '.' in ts:
        clean = ts.replace('/', '.').split('.')
        try:
            if len(clean) >= 3:
                y = int(clean[0])
                m = int(clean[1])
                d = int(clean[2])
                if y < 100: y += 2000
                return datetime(y, m, d).timestamp()
        except:
            pass
            
    return now.timestamp()

print(parse_to_timestamp("2026-06-10T19:57:46.3013+09:00"))
print(parse_to_timestamp("16:06:00"))
print(parse_to_timestamp("12:30"))
print(parse_to_timestamp("24/06/09"))
print(parse_to_timestamp("26.06.10"))

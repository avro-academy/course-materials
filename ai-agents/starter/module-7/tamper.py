"""Try to cover our tracks: edit one receipt and delete another, then check the log again."""
import json

import receipts

lines = receipts.LOG.read_text(encoding="utf-8").splitlines()
second = json.loads(lines[1])
second["args"]["session_id"] = "E3"          # pretend Mia was booked into a different session
lines[1] = json.dumps(second, ensure_ascii=False)
del lines[2]                                  # and remove the third receipt completely
receipts.LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("Edited receipt 2 and deleted receipt 3.")

count, problems = receipts.verify()
print(f"{count} receipts checked: " + ("all good" if not problems else "PROBLEMS\n- " + "\n- ".join(problems)))

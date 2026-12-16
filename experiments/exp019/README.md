# EXP-019 · Distinguishing identity confirmation from reported speech and questions

The [registration](../../docs/experiments/EXP-019-clarification/dang-ky.md) defines the comparison. The orchestrator reads S exactly once through EXP-018. Both branches receive a copy of the same record. Each emits a raw trace and a decision after applying constraints on the target, message version, and known roles.

The lightweight rule checks the target and proposition first. It leaves the record unchanged when it sees a question mark or a listed cue for an indirect question, reported speech, speculation, negation, or alternatives. It then reuses the identity rule from EXP-018 and keeps known roles. If the original rule leaves a person slot open, the new rule looks before a role-matching span for a cue that the speaker is clarifying their meaning. The span may be quoted, and the reply may include a reference to the message. Fill a slot only when exactly one role and name can be matched to the span. Cues are matched by local text patterns. Negation scope or nested quotations can make whole-sentence matching incorrect. See run.py for the patterns and their order. The updater does not read the original S.

## Reproduce the development checks from the repository root

Use Python 3.10 or later with assertions enabled. The two batches, expected outputs, and development annotations come from EXP-018. Only the post-run check reads the opened annotations. The two prediction branches never access them.

```sh
d=$(mktemp -d)
a=/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72
python3 -m experiments.exp019.run --input experiments/exp018/dev.json --output "$d/dev.json"
python3 -m experiments.exp019.run --input "$a/input.json" --output "$d/open.json"
python3 -m experiments.exp019.check_dev "$a" "$d/dev.json" "$d/open.json"
```

Nhánh cũ tái lập đủ 29 bản đọc và vết cập nhật gốc. Luật mới điền đúng vai, người và hai nguồn trong sáu ca hồi quy cùng khuôn. Dấu băm SHA-256 của đầu ra dev chín ca là `f29de4353985f4546a70a8be62f32c19b0bf674f4a851a46f99575fb4dc81ee6`, của 20 ca đã mở là `990c10fec59cfa5b401c4f0caf5c953b204e942b8fb3909d8af0d1a9eda914ef`. Bốn lời trả lời độc lập còn niêm khi khóa mã; kết quả trên dev chỉ kiểm việc khôi phục hành vi đã biết.

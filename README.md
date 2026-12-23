# tungnx-sdd-kit

Một luồng làm việc theo spec, ghép từ 4 bộ và ghim phiên bản cho mọi repo:

| Tầng | Bộ | Dùng để |
|---|---|---|
| Ý định, kiến trúc | [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) | PRD và kiến trúc cho việc lớn |
| Hợp đồng thay đổi | [OpenSpec](https://github.com/Fission-AI/OpenSpec) | Đề xuất, spec, lưu hành vi hiện tại |
| Thực thi | [Superpowers](https://github.com/obra/superpowers) | Kế hoạch, TDD, debug, review, PR |
| Bài học | [Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) | Ghi lại điều từng hiểu sai |

Kit không chứa code của 4 bộ. Nó giữ phiên bản (`versions.json`), 3 skill cầu nối, schema OpenSpec và luật chung cho `AGENTS.md`.

## Cài đặt

Cần Python 3.11+, git, Node 22+; thêm `uv` nếu dùng BMAD.

```bash
git clone git@github.com:tungnxprintway/tungnx-sdd-kit.git ~/tungnx-sdd-kit
~/tungnx-sdd-kit/install
```

Chỉ một lệnh đó. Nó hỏi lần lượt:

1. **Việc:** cài hoặc cập nhật, kiểm tra, gỡ.
2. **Agent:** agent có trên máy được đánh dấu sẵn.
3. **Phạm vi:** theo project, hoặc global.
4. **Repo:** chọn trong danh sách repo tìm thấy ở thư mục nhà, hoặc nhập đường dẫn.
5. **BMAD:** có tạo thư mục kế hoạch không, và đặt ở đâu.
6. **Tóm tắt và xác nhận.** Trước bước này chưa có gì bị thay đổi.

Sau đó nó tự cài lệnh `openspec`, cài skill, tạo `openspec/`, thêm luật vào `AGENTS.md` rồi kiểm tra lại. Cuối cùng nó in ra lệnh tương đương để chạy lại mà không cần hỏi.

| | Theo project (khuyên dùng) | Global |
|---|---|---|
| Skill nằm ở | Từng repo | Thư mục nhà, mọi project đều thấy |
| Phiên bản | Mỗi repo tự ghim, máy khác cài lại đúng bản | Một bản chung cho cả máy |
| Repo vẫn cần | `openspec/`, `AGENTS.md` | `openspec/`, `AGENTS.md` |

Cài xong, commit `skills-lock.json` (nếu cài theo project), `openspec/`, `AGENTS.md`, `CLAUDE.md` và `.gitignore`. Thư mục skill không commit.

Kit không ghi đè và không xóa thứ nó không tạo ra: skill trùng tên từ nguồn khác, skill đã sửa tay, `openspec/` có sẵn. Lệnh gỡ bỏ qua repo chưa cài kit, và giữ nguyên `openspec/` nếu trong đó có bất kỳ file nào của bạn.

### Lệnh không cần hỏi

Sau lần cài đầu, gõ `sdd-kit` ở đâu cũng được. Không kèm gì thì mở lại menu.

| Lệnh | Việc |
|---|---|
| `sdd-kit init [repo...] [--global] [--agent <id>]` | Cài hoặc cập nhật |
| `sdd-kit restore [repo]` | Cài lại theo lockfile sau khi clone |
| `sdd-kit doctor [repo...]` | So repo với kit |
| `sdd-kit uninstall [repo...] [--global]` | Gỡ skill và luật; giữ spec và change của bạn |
| `sdd-kit planning <thư mục> --repo <repo>` | Tạo hoặc cập nhật thư mục BMAD |
| `sdd-kit upstream check` / `bump` | Xem / lấy bản mới của 4 bộ |

## Tình huống → bắt đầu từ đâu

Không chắc thì gọi `sdd-start`, nó tự chọn luồng.

| Tình huống | Gọi |
|---|---|
| Ý tưởng còn mơ hồ | Thư mục kế hoạch: `bmad-agent-analyst` |
| Việc lớn, nhiều phần, hoặc đụng nhiều repo | Thư mục kế hoạch: `bmad-agent-pm` → `bmad-agent-architect` |
| Có PRD rồi, muốn làm epic E01 | Repo code: `sdd-plan <đường dẫn PRD> E01` |
| Thêm hoặc đổi hành vi, yêu cầu đã rõ | `sdd-plan <mô tả>` |
| Có sẵn GitHub issue | `sdd-plan #123` |
| Change đã duyệt, bắt đầu code | `executing-plans` |
| Plan dài, các task độc lập | `subagent-driven-development` (tốn hơn nhiều) |
| Bug, test hỏng | `systematic-debugging` |
| Refactor, docs, nâng version | Làm luôn, rồi `sdd-finish` |
| Yêu cầu đổi khi đang làm | `openspec-update-change` |
| Code xong, đã review | `sdd-finish` |
| Bài học cũ bị trùng hoặc lỗi thời | `ce-compound refresh` |

## Cầu nối

| Từ → sang | Cách nối | Kiểm tra bằng |
|---|---|---|
| BMAD → OpenSpec | `sdd-plan` chuyển từng mã (`CAP-1`, `FR-3`, `INV-2`, `AD-4`) vào spec, design hoặc plan | `trace.py`: mã của epic bị bỏ sót, hoặc PRD chưa `final`, là báo lỗi. Yêu cầu không có mã thì phải tự đọc lại |
| OpenSpec → Superpowers | Schema `sdd` cho `writing-plans` viết thẳng `tasks.md` | Cả hai công cụ cùng đọc được một file |
| Superpowers → Compound → OpenSpec | `sdd-finish`: bài học → archive → kiểm tra lại → PR | `openspec validate --all --strict` và kiểm tra của repo |

## Agent

Skill nằm ở `.agents/skills`. Agent nào không đọc thư mục đó thì được link tới.

| Agent | Ghi chú |
|---|---|
| Claude Code, omp, Antigravity | Đã thử, thấy đủ skill |
| Hermes | Khi cài theo project, kit tự chạy `hermes skills trust` cho repo |
| Codex, OpenCode, Cursor, Gemini CLI, Copilot | Có trong menu, chưa thử trên máy thật |
| Agent khác | Chọn "Agent khác…" rồi nhập id của [skills CLI](https://github.com/vercel-labs/skills) |

## Khi upstream ra bản mới

Mỗi thứ Hai, GitHub Actions thử nâng cả 4 bộ, chạy test cầu nối, rồi mở hoặc cập nhật một issue ghi thay đổi và kết quả. Nó không tự nâng. Muốn nâng:

```bash
sdd-kit upstream check                 # skill nào đổi, đổi bao nhiêu
sdd-kit upstream bump superpowers      # nâng một bộ, sinh lại schema
python3 -m unittest discover tests     # cầu nối còn chạy không
git diff && git commit -am "chore: bump superpowers" && git push
sdd-kit init ~/du-an                   # rồi mới cập nhật từng repo
```

Test hỏng nghĩa là bản mới làm gãy cầu nối: sửa `overlay/` hoặc `skills/`, hoặc ở lại bản cũ. Test không đánh giá được skill mới có hay hơn không, nên hãy đọc link so sánh trước khi nâng.

## Sửa kit

- Luật chung cho repo: `templates/agents-repo.md`
- Định dạng plan: `overlay/`, rồi chạy `sdd-kit upstream bump` để sinh lại `openspec-schema/`. Không sửa tay thư mục này.
- Thêm hoặc bỏ skill: danh sách `skills` trong `versions.json`
- Luật riêng của một repo để ở repo đó, ngoài khối `sdd-kit`. Không đưa nội dung nội bộ hay PRD vào kit.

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
~/tungnx-sdd-kit/bin/sdd-kit setup                  # mỗi máy một lần
sdd-kit init ~/du-an                                # cài vào repo code
sdd-kit planning ~/ke-hoach --repo ~/du-an          # thư mục BMAD, khi có việc lớn
```

Sau `init`, commit `skills-lock.json`, `openspec/`, `AGENTS.md`, `CLAUDE.md` và `.gitignore`. Thư mục skill không commit; máy khác chạy `sdd-kit restore .` để cài lại đúng bản.

| Lệnh | Việc |
|---|---|
| `init` | Cài, hoặc cập nhật repo lên bản hiện tại của kit |
| `restore` | Cài lại theo lockfile sau khi clone |
| `doctor` | So repo với kit, báo chỗ lệch |
| `uninstall` | Gỡ skill và luật; giữ spec và change của bạn |
| `upstream check` / `bump` | Xem / lấy bản mới của 4 bộ |

`init` dừng lại, không ghi đè, khi gặp skill trùng tên từ nguồn khác hoặc skill bạn đã tự sửa.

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

Skill nằm ở `.agents/skills`, và được link sang `.claude/skills` cho Claude Code.

| Agent | Cần làm thêm |
|---|---|
| Claude Code, omp, Antigravity | Không |
| Codex, OpenCode | Không; hai agent này đọc `.agents/skills`, nhưng chưa thử trên máy thật |
| Hermes | Thêm đường dẫn repo vào `skills.trusted_project_dirs` trong `~/.hermes/config.yaml` |
| Agent khác | `sdd-kit init . --agent <id>`, với id của [skills CLI](https://github.com/vercel-labs/skills) |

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

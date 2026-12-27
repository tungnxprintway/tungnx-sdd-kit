# tungnx-sdd-kit

Bộ kit giúp agent (Claude Code, omp, Hermes, Antigravity...) làm việc có quy trình: **hiểu yêu cầu → viết kế hoạch → chờ bạn duyệt → code và test → mở PR → bạn bảo thì mới merge, deploy**, thay vì lao vào code ngay.

**Mục lục**

1. [Cài đặt](#1-cài-đặt)
2. [Hiểu trong 1 phút](#2-hiểu-trong-1-phút)
3. [Cách gọi skill bằng `/`](#3-cách-gọi-skill-bằng-)
4. [Workflow Tính năng](#4-workflow-tính-năng) (dùng nhiều nhất)
5. [Workflow Sửa bug](#5-workflow-sửa-bug)
6. [Workflow Việc nhỏ](#6-workflow-việc-nhỏ)
7. [Workflow Cải thiện kiến trúc](#7-workflow-cải-thiện-kiến-trúc)
8. [Workflow Việc lớn](#8-workflow-việc-lớn)
9. [Tình huống hay gặp giữa chừng](#9-tình-huống-hay-gặp-giữa-chừng)
10. [Tra cứu: tất cả skill](#10-tra-cứu-tất-cả-skill)
11. [Tra cứu: lệnh trên terminal](#11-tra-cứu-lệnh-trên-terminal)
12. [Bảo trì kit](#12-bảo-trì-kit)

---

## 1. Cài đặt

Cần có sẵn Python 3.11+, git, Node 22+. Nếu dùng BMAD thì cần thêm `uv`.

```bash
git clone https://github.com/tungnxprintway/tungnx-sdd-kit.git ~/tungnx-sdd-kit
~/tungnx-sdd-kit/setup
```

**Chỉ có một lệnh `setup` này, dùng cho mọi việc:** cài lần đầu, cập nhật, gỡ, và tải lại skill khi clone project sang máy khác. Chọn bằng phím mũi tên và Enter, không chắc thì cứ Enter theo gợi ý:

| Câu hỏi | Nên chọn |
|---|---|
| Bạn muốn làm gì? | Cài hoặc cập nhật |
| Cài cho những agent nào? | Agent có trên máy đã được đánh dấu sẵn |
| Phạm vi? | **Theo project**: mỗi repo giữ phiên bản riêng, không ảnh hưởng nhau |
| Cài vào repo nào? | Bấm Space để chọn, chọn nhiều repo được |
| Có dùng BMAD không? | **Không**. Việc lớn đã có `wayfinder`. Chỉ chọn Có khi cần viết PRD, kiến trúc cho người khác duyệt. Repo đang có BMAD mà chọn Không thì kit gỡ BMAD, giữ lại tài liệu đã viết |
| Repo nào có giao diện web? | Repo thấy có React, Vue, Svelte... trong `package.json` đã được đánh dấu sẵn. Web kiểu khác (HTML thuần, Django, Streamlit...) thì tự bấm Space để đánh dấu |
| Cài đặt? | Xem lại tóm tắt rồi chọn Có. Trước bước này chưa có gì thay đổi |

Cài xong:

1. Commit các file mới trong repo (đừng lo thư mục skill và `_bmad/`, git đã bỏ qua): `skills-lock.json`, `openspec/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`.
2. **Mở phiên agent mới.** Phiên đang mở có thể chưa thấy skill.

**Đang dùng bản cũ, skill tên `sdd-*`?** Chạy lại `setup` một lần, kit tự thay bằng `tnkit-*`.

---

## 2. Hiểu trong 1 phút

Có hai nơi để gõ, đừng nhầm:

| Nơi | Gõ gì | Khi nào |
|---|---|---|
| **Terminal** | `sdd-kit` | Cài, cập nhật, gỡ. Rất ít khi dùng |
| **Khung chat với agent** | `/tnkit-start`, `/tnkit-plan`... | Hằng ngày |

**Chỉ hỏi hoặc check data?** Không cần workflow, gõ `/tnkit-start` rồi hỏi, agent trả lời luôn:

```text
/tnkit-start doanh thu hôm qua theo từng xưởng là bao nhiêu?
/tnkit-start vì sao đơn 12345 đang ở trạng thái chờ?
```

Lúc này nó chỉ đọc: không sửa file, không tạo change, không mở PR. Số liệu phải kèm câu query, nguồn và thời điểm. Nếu thấy lỗi, nó báo nguyên nhân rồi hỏi bạn có muốn sửa không.

**Cần sửa gì đó trong repo?** Bạn chỉ làm 4 thứ:

```mermaid
flowchart LR
  A["Bạn: nói yêu cầu"] --> W["Bạn: chốt workflow"]
  W --> B["Agent: viết kế hoạch"]
  B --> C["Bạn: duyệt"]
  C --> D["Agent: code, test, mở PR"]
  D --> E["Bạn: đọc mục Risk, bảo merge"]
```

**Chỉ cần nhớ 2 lệnh**, còn merge và deploy thì nói thẳng `merge`, `deploy production`:

| Lệnh | Để | Ví dụ |
|---|---|---|
| `/tnkit-start` | **Nhờ mọi việc**. Chỉ hỏi thì trả lời luôn; cần sửa thì đề xuất workflow, bạn chốt, rồi nó làm | `/tnkit-start thêm bộ lọc theo tháng` |
| `/tnkit-help` | **Không biết gõ gì tiếp**. Nó xem bạn đang ở đâu, chỉ lệnh tiếp theo, không tự làm gì | `/tnkit-help giờ làm gì tiếp?` |

Khi cần sửa, `/tnkit-start` đề xuất workflow như sau, rồi chờ bạn chốt:

| Việc của bạn | Workflow | Trước khi lập kế hoạch | Có phải duyệt kế hoạch? |
|---|---|---|---|
| Người dùng sẽ thấy khác đi | **Tính năng** | | **Có** |
| Có thứ đang chạy sai | **Sửa bug** | `systematic-debugging` tìm nguyên nhân gốc | Không, nếu đã rõ thế nào là đúng |
| Không ai thấy khác gì: đổi tên, sửa tài liệu, nâng version | **Việc nhỏ** | | Không |
| Không ai thấy khác gì, nhưng code khó sửa, khó test | **Cải thiện kiến trúc** | `improve-codebase-architecture` tìm chỗ cần sửa, bạn chọn một | **Có** |
| Quá lớn hoặc quá mơ hồ cho một phiên, nhiều repo | **Việc lớn** | `wayfinder` chốt từng câu hỏi | **Có**, từng phần |

**Xương sống của mọi workflow là spec**, luôn đủ 3 bước này:

```text
/tnkit-plan  →  code  →  /tnkit-finish
```

**Xong mỗi bước, agent dừng lại và đưa sẵn một lệnh cho bước sau.** Bạn trả lời ngắn để nó làm tiếp ngay, hoặc copy lệnh đó sang session mới. Muốn nó chạy một mạch không dừng thì nói *"chạy hết tới PR"*. Việc nhỏ và bug đã rõ thế nào là đúng thì nó tự chạy một mạch tới PR.

Các skill khác tham gia khi cần, và đã cần thì agent **phải** dùng: thêm hay sửa hành vi thì có `test-driven-development` (viết test trước), gặp lỗi lạ thì có `systematic-debugging`, có màn hình thì có bộ skill giao diện... Danh sách đầy đủ nằm trong `AGENTS.md` của từng repo.

Muốn khỏi bị hỏi thì nói luôn tên workflow trong yêu cầu: *"làm theo workflow Sửa bug"*.

Bốn chữ sẽ gặp thường xuyên:

| Chữ | Nghĩa |
|---|---|
| **Change** | Một thay đổi đang làm. Là một thư mục trong `openspec/changes/` |
| **Spec** | Mô tả hệ thống phải hoạt động thế nào. Nằm trong `openspec/specs/` |
| **Tasks** | Danh sách việc phải làm của một change, có ô tick |
| **Archive** | Đóng change đã xong, và cập nhật spec theo nó |

---

## 3. Cách gọi skill bằng `/`

| Agent | Gõ | Ví dụ |
|---|---|---|
| Claude Code, Antigravity, Hermes | `/tên-skill` | `/tnkit-start thêm bộ lọc theo tháng` |
| **omp** | `/skill:tên-skill` | `/skill:tnkit-start thêm bộ lọc theo tháng` |
| Codex | `$tên-skill` | `$tnkit-start thêm bộ lọc theo tháng` |

> **Dùng omp thì chú ý:** gõ `/tnkit-start` sẽ không nạp skill. Phải là `/skill:tnkit-start`.

Các ví dụ bên dưới viết theo kiểu `/tên-skill`. Phần chữ sau tên skill là yêu cầu của bạn, viết tiếng Việt bình thường.

---

## 4. Workflow Tính năng

**Dùng khi:** kết quả người dùng nhìn thấy sẽ khác đi. Ví dụ thêm bộ lọc, đổi cách tính một chỉ số, thêm cột, đổi API, đổi lịch chạy.

### Tóm tắt

| Bước | Ai làm | Gõ gì |
|---|---|---|
| 1. Nói yêu cầu | Bạn | `/tnkit-plan <yêu cầu>` |
| 2. Viết kế hoạch | Agent | |
| 3. Đọc và duyệt | **Bạn** | `duyệt` |
| 4. Code, test, review | Agent | Trả lời ở bước 3, hoặc dán lệnh nó đưa vào session mới |
| 5. Mở PR | Agent | `/tnkit-finish <tên-change>` |
| 6. Merge, deploy | Agent, **khi bạn bảo** | `merge`, rồi `deploy production` |

### Bước 1: Nói yêu cầu

```text
/tnkit-plan thêm bộ lọc theo tháng vào trang báo cáo.
Mặc định là tháng hiện tại. Phải giữ lựa chọn khi tải lại trang.
```

Có sẵn GitHub issue thì chỉ cần:

```text
/tnkit-plan #123
```

Yêu cầu tốt trả lời được 3 câu: **muốn gì**, **hiểu là xong khi nào**, **không được làm hỏng cái gì**. Thiếu chỗ nào quan trọng, agent sẽ hỏi lại.

### Bước 2: Agent viết kế hoạch

Nó tạo thư mục `openspec/changes/<tên-change>/`, chưa đụng vào code:

| File | Trả lời câu hỏi |
|---|---|
| `proposal.md` | Vì sao làm, thay đổi gì? |
| `specs/.../spec.md` | Làm xong thì hệ thống phải hoạt động thế nào? |
| `design.md` | Làm bằng cách nào? (chỉ có khi cần) |
| `tasks.md` | Gồm những việc gì, kiểm tra từng việc ra sao? |

Rồi nó **dừng lại chờ bạn**.

### Bước 3: Bạn duyệt

Đây là bước quan trọng nhất, sửa ở đây rẻ hơn sửa code rất nhiều. Không cần đọc hết, xem 4 điểm:

- [ ] **Đúng ý chưa?** Đọc `spec.md`, nhất là các dòng `WHEN ... THEN ...` (khi... thì...).
- [ ] **Có thừa không?** Việc nào bạn không yêu cầu thì bảo bỏ.
- [ ] **Có thiếu không?** Trường hợp dữ liệu trống, sai, trùng, quyền truy cập.
- [ ] **Kiểm tra được không?** Mỗi task trong `tasks.md` phải có cách kiểm tra.

Chưa ổn thì nói thẳng, agent sửa rồi hỏi lại:

```text
Bỏ task 3. Thêm trường hợp tháng không có dữ liệu thì hiện "Chưa có dữ liệu".
```

Ổn thì có hai cách:

- **Làm tiếp ở đây:** trả lời `duyệt`.
- **Làm ở session mới:** copy lệnh nó đưa. Dán lệnh nghĩa là bạn đã duyệt. Kế hoạch đã commit nên session mới đọc được.

### Nếu có màn hình

Đã cài bộ skill giao diện thì agent tự làm thêm hai việc:

- **Trước khi lập kế hoạch**, nếu là màn hình mới: hỏi bạn vài câu về người dùng, trạng thái, bố cục (`/impeccable shape`).
- **Trước khi mở PR:** mở trang thật ra xem, soát lỗi giao diện, và đính ảnh chụp vào PR.

Agent không được tự sửa `DESIGN.md` hay màu sắc chung. Muốn đổi thì nó phải hỏi bạn.

### Bước 4: Agent code

Agent tự chọn cách chạy hợp với kế hoạch và đưa **đúng một lệnh**. Hầu hết là dòng đầu tiên. Bạn muốn cách khác thì cứ nói:

| Lệnh | Cách làm | Agent chọn khi |
|---|---|---|
| `/executing-plans làm change <tên-change>` | Một agent làm lần lượt từng task, review một lần ở cuối. **Rẻ nhất** | Mặc định |
| `/tnkit-execute <tên-change>` | Các task độc lập chạy **cùng lúc**, mỗi task một bản copy code riêng (worktree), rồi gộp về nhánh của change. Review một lần ở cuối | Kế hoạch dài, có từ 3 task trở lên chạy được cùng lúc |
| `/subagent-driven-development làm change <tên-change>` | Mỗi task một agent mới và một lượt review, làm lần lượt. **Kỹ nhất, tốn nhất** | Kế hoạch dài mà task sau cần task trước, hoặc sai thì trả giá đắt |

Cách nào cũng viết test trước, code cho test qua, tick vào `tasks.md` và commit. Bạn không cần ngồi canh. Nó chỉ dừng giữa chừng khi gặp việc nguy hiểm hoặc kế hoạch sai nặng.

Đang làm mà hết phiên thì mở session mới và gõ lại đúng lệnh đó, nó làm tiếp từ task chưa tick, hoặc từ lượt review cuối nếu đã tick hết. Quên đang chạy cách nào thì gõ `/tnkit-help`.

### Bước 5: Agent mở PR

Code và review xong, trả lời để nó làm tiếp, hoặc mở session mới:

```text
/tnkit-finish <tên-change>
```

Nó lần lượt:

1. **Soát bảo mật**, khi code đụng đăng nhập, phân quyền, secret, SQL, đường dẫn file.
2. **Ghi bài học**, nếu có. Lỗi đã từng ghi mà vẫn lặp lại thì lần này phải thành test hoặc luật lint.
3. Archive change, rồi **chạy lại kiểm tra trên bản cuối**.
4. Mở PR theo [chuẩn viết](#chuẩn-viết-commit-pr-ticket).

### Bước 6: Merge và deploy

Agent không bao giờ tự merge hay tự deploy. Bạn đọc mục **Risk** trong PR rồi ra lệnh. Mục đó nói mức rủi ro, **có hoàn tác được không** và **hỏng thì ai bị ảnh hưởng**.

| Bạn nói | Agent làm | Rồi dừng |
|---|---|---|
| `merge`, `merge PR 12`, `merge cả 4` | Ghép PR với nhánh chính mới nhất ở một bản copy tạm, chạy kiểm tra ở đó, đạt thì mới merge | Báo commit mới, **không deploy** |
| `deploy production` | Chờ CI xanh đúng commit đó, deploy theo runbook của project, rồi kiểm tra | Báo đang chạy bản nào |
| `merge và deploy production` | Lần lượt cả hai | Dừng ngay nếu một bước hỏng |

**Vì sao phải thử lại trước khi merge?** Hai PR đều xanh, không xung đột, gộp lại vẫn có thể hỏng nhau.

Nói `deploy` mà không nói môi trường thì agent hỏi lại. Nó không bao giờ tự dùng `force` để vượt cổng kiểm tra.

### Kế hoạch to hoặc đụng nhiều spec

- **Một change luôn có một `tasks.md`**, dù đụng bao nhiêu spec. Mỗi task ghi `Blocked by`: phải chờ task nào xong trước. Task nào không phải chờ nhau thì chạy cùng lúc được.
- **Phần nào ship riêng được thì tách thành change riêng**, mỗi change một PR. Agent ghi các change còn lại vào mục `Next changes` trong `proposal.md`, và nhắc bạn sau khi mở PR.

---

## 5. Workflow Sửa bug

**Dùng khi:** có thứ đang chạy sai, báo lỗi, test hỏng, số liệu lệch.

### Bước 1: Mô tả lỗi

```text
/systematic-debugging trang báo cáo hiện doanh thu tháng 11 bằng 0.
Đúng ra phải khoảng 1,2 tỷ. Bắt đầu sai từ sáng nay, tháng 10 vẫn đúng.
```

Nên có: **đang thấy gì**, **đúng ra phải thế nào**, **bắt đầu từ khi nào**, và thông báo lỗi nguyên văn nếu có. Đừng đoán nguyên nhân thay agent, trừ khi bạn chắc.

### Bước 2: Agent tìm nguyên nhân gốc

Nó tái hiện lỗi và tìm nguyên nhân **trước khi sửa**. Nếu thấy nó sửa thử hết chỗ này đến chỗ khác, nhắc:

```text
Dừng lại. Nguyên nhân gốc là gì, bằng chứng đâu?
```

### Bước 3: Agent lập kế hoạch rồi sửa

Nó tạo một change nhỏ bằng `/tnkit-plan`: nguyên nhân gốc, thế nào là đúng, và bước đầu tiên luôn là viết test tái hiện lỗi. Spec chưa ghi hành vi đúng thì bổ sung vào spec. Sau đó nó sửa cho test qua và giữ test đó lại để lỗi không quay lại.

**Có phải duyệt không?**

| Tình huống | Agent làm gì |
|---|---|
| Rõ ràng thế nào là đúng (doanh thu đang hiện bằng 0) | Tóm tắt kế hoạch rồi sửa luôn |
| Có nhiều cách hiểu thế nào là đúng (đơn hủy có tính vào doanh thu không?) | **Chờ bạn duyệt** kế hoạch |
| Muốn sửa thì phải đổi điều đã ghi trong spec | **Chờ bạn duyệt** kế hoạch |

### Bước 4: Kết thúc

```text
/tnkit-finish
```

Nếu nguyên nhân khác với điều mọi người vẫn nghĩ, bài học được lưu vào `docs/solutions/`. Lần sau agent đọc lại trước khi làm.

---

## 6. Workflow Việc nhỏ

**Dùng khi:** đổi tên, sửa tài liệu, nâng version, dọn code trong một chỗ. Người dùng không thấy gì khác.

```text
/tnkit-start đổi tên biến o thành order trong report.py, làm theo workflow Việc nhỏ
```

Agent vẫn tạo một change, nhưng rất ngắn: vài dòng lý do, thường chỉ một task, và ghi rõ là không đổi spec. Bạn không phải duyệt, nó làm luôn rồi mở PR.

**Phân vân giữa Việc nhỏ và Tính năng?** Hỏi: *"Người dùng hoặc hệ thống khác có thấy khác đi không?"* Có thì là Tính năng.

---

## 7. Workflow Cải thiện kiến trúc

**Dùng khi:** code vẫn chạy đúng nhưng khó sửa, khó test, hoặc muốn hiểu một việc phải mở quá nhiều file. Kết quả người dùng thấy không đổi.

### Bước 1: Nói chỗ cần xem

```text
/tnkit-start cải thiện kiến trúc phần phân quyền
```

Không nói chỗ nào thì agent tự tìm trong những phần hay bị sửa gần đây.

### Bước 2: Chọn một đề xuất

Agent đọc code bằng `/improve-codebase-architecture`, rồi mở một báo cáo HTML trong trình duyệt. Mỗi đề xuất có vấn đề, cách sửa, hình trước và sau, và mức nên làm. Báo cáo nằm ở thư mục tạm, không vào repo.

Bạn chọn **một** đề xuất. Mỗi đề xuất là một change riêng.

### Bước 3: Trả lời câu hỏi

Agent hỏi kỹ về đề xuất đó theo từng vòng, câu nào cũng có gợi ý sẵn. Đồng ý hết thì trả lời `yes hết`. Thuật ngữ mới được ghi vào glossary, quyết định khó đảo ngược thì ghi thành ADR.

### Bước 4: Duyệt kế hoạch

Từ đây giống workflow Tính năng, bắt đầu từ bước 2. Khi duyệt, xem thêm:

- [ ] Có test giữ nguyên hành vi hiện tại **trước khi** chuyển code không?
- [ ] Code cũ có được xóa hẳn không, hay để song song hai bản?

---

## 8. Workflow Việc lớn

**Dùng khi:** việc quá lớn hoặc quá mơ hồ cho một phiên, gồm nhiều phần, hoặc đụng nhiều repo.

Ý tưởng: ghi ra mọi câu hỏi phải chốt, chốt từng câu, rồi làm từng phần theo workflow Tính năng.

**Chưa chắc có phải việc lớn không?** Nếu một phiên bàn là xong thì gõ `/grill-with-docs <ý tưởng>`: agent hỏi vặn đến khi rõ, ghi luôn thuật ngữ và quyết định vào repo.

### Bước 1: Vẽ bản đồ

```text
/wayfinder cảnh báo bất thường và dự báo doanh thu cho xưởng, chưa rõ bắt đầu từ đâu
```

Agent hỏi bạn đích đến là gì, rồi tạo một issue GitHub làm **bản đồ**, bên dưới là các issue con. Mỗi issue con là **một câu hỏi phải chốt**, chưa phải việc code.

### Bước 2: Chốt từng câu hỏi

Mỗi phiên một câu:

```text
/wayfinder #476
```

| Loại câu hỏi | Ai làm |
|---|---|
| `research`: thiếu thông tin | Agent tự tra tài liệu, code, web, ghi báo cáo có nguồn |
| `prototype`: phải nhìn, phải thử mới biết | Agent làm bản thử, bạn xem rồi chọn |
| `grilling`: cần bạn quyết | Agent hỏi, câu nào cũng có gợi ý sẵn |
| `task`: phải làm tay trước, như xin quyền | Agent làm phần làm được, phần còn lại đưa bạn danh sách |

### Bước 3: Làm từng phần

Hết câu hỏi thì mỗi phần thành một kế hoạch riêng:

```text
/tnkit-plan #476 cảnh báo bất thường
```

Từ đây giống hệt workflow Tính năng, bắt đầu từ bước 2. Phần nào đụng 2 repo thì làm ở mỗi repo một change.

### Cách khác: BMAD, khi cần tài liệu cho người khác duyệt

BMAD viết PRD, thiết kế màn hình và kiến trúc thành tài liệu đầy đủ. Mặc định kit không cài. Muốn có thì chạy `sdd-kit setup ~/du-an --bmad`, hoặc chạy lại `setup` và chọn Có. Một việc chỉ đi theo một trong hai cách.

| Lúc cài bạn chọn | Mở agent ở | Tài liệu nằm ở |
|---|---|---|
| Trong project | Chính project đó | `docs/planning/` |
| Thư mục riêng | `~/sdd-planning` | `~/sdd-planning/_bmad-output/` |

**Bàn ý tưởng** (bỏ qua nếu đã rõ), chọn một cái hợp với bạn lúc này:

| Bạn đang | Gõ |
|---|---|
| Chưa có ý tưởng, cần nghĩ nhiều hướng | `/bmad-brainstorming ...` |
| Có một ý tưởng, muốn thử xem có đứng vững không | `/bmad-forge-idea ...` |
| Chưa rõ vấn đề là gì, ai cần | `/bmad-agent-analyst ...` |
| Cần điều tra code, dữ liệu, tài liệu trước | `/bmad-deep-recon ...` |

**Viết tài liệu:**

| Thứ tự | Gõ | Kết quả | Khi nào |
|---|---|---|---|
| 1 | `/bmad-agent-pm viết PRD cho...` | **PRD**: yêu cầu, chia thành các phần lớn `E01`, `E02`... | Luôn làm |
| 2 | `/bmad-agent-ux-designer thiết kế màn hình cho E01` | Luồng thao tác, các trạng thái trống, đang tải, lỗi | Khi có màn hình |
| 3 | `/bmad-agent-architect thiết kế kiến trúc cho PRD này` | Quyết định kỹ thuật | Khi có quyết định lớn, khó đảo ngược |

Các skill này hỏi khá nhiều, đó là chủ đích. Mỗi bước nên mở một phiên chat mới.

Project đã có `DESIGN.md` thì UX designer làm theo file đó và không được sửa nó. Muốn đổi màu, đổi component thì nó chỉ ghi thành đề xuất để bạn quyết.

Xong khi các tài liệu đều ghi `status: final` ở đầu file. Rồi làm từng phần trong project:

```text
/tnkit-plan <đường-dẫn>/prd.md E01
```

Có tài liệu UX hay kiến trúc thì đưa luôn đường dẫn của chúng.

`E02` cần `E01` thì merge `E01` xong rồi mới làm; không cần thì làm song song ở session khác được.

Agent có script kiểm tra không bỏ sót mã yêu cầu nào trong PRD. Yêu cầu viết bằng lời mà không có mã thì script không thấy, nên lúc duyệt bạn vẫn nên đọc lại PRD.

---

## 9. Tình huống hay gặp giữa chừng

| Tình huống | Làm gì |
|---|---|
| **Không biết làm gì tiếp** | `/tnkit-help giờ làm gì tiếp?` |
| **Đọc câu trả lời mà không hiểu** | `/wait-what`: agent giải thích lại, ngắn và dễ hơn |
| **Sắp gửi số cho người khác** | `/validate-data doanh thu tháng 11 theo xưởng`: soát join nhân dòng, lệch múi giờ, so kỳ chưa đủ ngày... |
| Agent lao vào code, không lập kế hoạch | `Dừng lại, dùng /tnkit-start` |
| Đang làm thì **đổi ý** | `/openspec-update-change đổi thành...`, rồi duyệt lại |
| Hết phiên, **hôm sau làm tiếp** | `/tnkit-start làm tiếp change <tên-change>` |
| Quên tên change | Trong terminal: `openspec list` |
| **Bỏ hẳn** một change | `Bỏ change <tên-change>, xóa thư mục của nó, đừng archive` |
| **Muốn merge, deploy** | `merge`, `deploy production`. Session mới thì `/tnkit-ship merge 45` |
| Sợ sửa chỗ này hỏng chỗ khác | `/blast-radius <thay đổi>`: tìm chỗ bị ảnh hưởng, chạy thử để chứng minh |
| Muốn soát bảo mật một nhánh hay PR | `/pr-security-review` |
| Kế hoạch dài, nhiều task độc lập | `/tnkit-execute <tên-change>`: chạy song song |
| Kế hoạch dài, cần thật kỹ | `/subagent-driven-development`: mỗi task một agent và một lượt review, **tốn hơn nhiều** |
| Có người góp ý trên PR | `/receiving-code-review xử lý góp ý trên PR #45` |
| Muốn review thêm lần nữa | `/requesting-code-review` |
| Agent nói "xong" mà bạn không tin | `/verification-before-completion` |
| Bài học trong `docs/solutions/` bị trùng, cũ | `/ce-compound refresh` |
| Gõ `/...` mà không thấy skill | Mở phiên mới. Vẫn không thấy thì chạy `sdd-kit doctor` trong repo |

---

## 10. Tra cứu: tất cả skill

### Skill của kit này

Chỉ có 7 skill do kit viết, đều bắt đầu bằng `tnkit-`. Chúng nối các bộ kia lại với nhau, vì các bộ không biết đến nhau.

| Skill | Việc | Gọi skill gốc nào | Từ bộ |
|---|---|---|---|
| `/tnkit-start` | Trả lời câu hỏi, hoặc đề xuất workflow để bạn chốt | `systematic-debugging` khi là bug | Superpowers |
| | | `improve-codebase-architecture` khi cải thiện kiến trúc | mattpocock |
| `/tnkit-plan` | Biến yêu cầu, issue, PRD thành kế hoạch để duyệt | `openspec-propose`, `openspec-update-change` | OpenSpec |
| | | `writing-plans` | Superpowers |
| `/tnkit-execute` | Làm kế hoạch đã duyệt, các task độc lập chạy song song | Khuôn giao việc, script và cách review của `subagent-driven-development` | Superpowers |
| | | `test-driven-development` | Superpowers |
| `/tnkit-finish` | Soát bảo mật, bài học, archive, kiểm tra lần cuối, mở PR | `pr-security-review` | super-board (bản gốc của Anthropic) |
| | | `ce-compound` | Compound Engineering |
| | | `openspec-archive-change` | OpenSpec |
| | | `verification-before-completion` | Superpowers |
| `/tnkit-ship` | Merge, deploy, chỉ khi bạn ra lệnh | Runbook của project | |
| `/tnkit-writing` | Chuẩn viết commit, PR, ticket, comment. Agent tự đọc, bạn không cần gõ | | Theo chuẩn của super-board |
| `/tnkit-help` | Trả lời "giờ làm gì tiếp", "nên dùng skill nào" | Không gọi skill nào | |

### Chuẩn viết commit, PR, ticket

Mọi repo dùng kit viết theo một chuẩn, lấy từ [Writing standard](https://erictechpro.github.io/super-board/writing-standard/) của super-board. Nó thay cho Conventional Commits.

```text
🐛 [fix] receipts: show a size error over 10 MB
```

| Thứ | Có gì |
|---|---|
| Commit | Emoji, loại, phạm vi, nội dung tối đa 72 ký tự, 1 đến 4 gạch đầu dòng |
| PR | Trạng thái, vấn đề, cách giải quyết, tiêu chí nghiệm thu kèm bằng chứng, lịch sử các vòng, ảnh trước và sau, **Risk** |
| Ghi chú trong PR | Mỗi file đổi có 3 câu: file để làm gì, đổi gì, vì sao quan trọng. Script tự đăng và cập nhật, không đăng trùng |
| Ticket | Vấn đề, bối cảnh, hướng sửa, tiêu chí nghiệm thu, rủi ro, chờ ticket nào |

Khác bản gốc ở chỗ: bỏ phần chỉ dành cho board tự động của super-board (nhãn máy đọc, tên các lane), thêm khối ghi quyết định và việc để lại sau, và cho phép tiền tố mã task trong tiêu đề PR. Bản đầy đủ: [`skills/tnkit-writing/`](skills/tnkit-writing/SKILL.md).

### Skill gốc bạn có thể gõ

| Skill | Việc | Từ bộ |
|---|---|---|
| `/wayfinder` | Chia việc lớn, mơ hồ thành từng câu hỏi rồi chốt dần | mattpocock |
| `/grill-with-docs` | Hỏi vặn một ý tưởng đến khi rõ, ghi lại thuật ngữ và quyết định | mattpocock |
| `/prototype` | Làm bản thử để trả lời một câu hỏi thiết kế, không merge | mattpocock |
| `/research` | Tra cứu, ghi báo cáo có nguồn | mattpocock |
| `/blast-radius` | Tìm chỗ khác bị ảnh hưởng, chạy thử để chứng minh là an toàn | pstack |
| `/pr-security-review` | Soát bảo mật phần thay đổi, chỉ báo lỗi khai thác được | super-board |
| `/executing-plans` | Làm theo kế hoạch đã duyệt, một agent làm lần lượt | Superpowers |
| `/systematic-debugging` | Tìm nguyên nhân gốc rồi sửa bug | Superpowers |
| `/improve-codebase-architecture` | Tìm chỗ code cần tổ chức lại, xuất báo cáo có hình | mattpocock |
| `/grilling` | Hỏi vặn một kế hoạch hay ý tưởng đến khi rõ hết | mattpocock |
| `/wait-what` | Giải thích lại câu trả lời vừa rồi cho dễ hiểu | mattpocock |
| `/validate-data` | Soát số liệu, query, báo cáo trước khi dùng | Anthropic |
| `/openspec-update-change` | Sửa kế hoạch khi đổi ý | OpenSpec |
| `/subagent-driven-development` | Làm kế hoạch dài, lần lượt, mỗi task một agent và một lượt review | Superpowers |
| `/requesting-code-review` | Nhờ review | Superpowers |
| `/receiving-code-review` | Xử lý góp ý review | Superpowers |
| `/verification-before-completion` | Bắt agent đưa bằng chứng là đã chạy được | Superpowers |
| `/ce-compound refresh` | Dọn bài học cũ | Compound Engineering |

### Skill gốc agent tự gọi, bạn không cần gõ

| Skill | Được gọi khi | Từ bộ |
|---|---|---|
| `/openspec-propose`, `/openspec-archive-change`, `/openspec-sync-specs` | Tạo và đóng change | OpenSpec |
| `/writing-plans` | Viết `tasks.md` | Superpowers |
| `/test-driven-development` | Đang code | Superpowers |
| `/codebase-design` | Thiết kế hoặc đổi cách chia module | mattpocock |
| `/domain-modeling` | Thêm, sửa thuật ngữ trong glossary hoặc ADR | mattpocock |
| `/writing-for-agents` | Viết hoặc sửa skill, `AGENTS.md`, `CLAUDE.md` | mattpocock |

### Skill BMAD, chỉ có khi bạn chọn cài

| Skill | Việc |
|---|---|
| `/bmad-brainstorming` | Nghĩ ra nhiều ý tưởng |
| `/bmad-forge-idea` | Phản biện một ý tưởng đến khi vững, hoặc bỏ |
| `/bmad-agent-analyst` | Mary: làm rõ vấn đề và người dùng |
| `/bmad-deep-recon` | Điều tra có dẫn chứng |
| `/bmad-agent-pm` | John: viết PRD |
| `/bmad-agent-ux-designer` | Sally: thiết kế màn hình và luồng thao tác |
| `/bmad-agent-architect` | Winston: thiết kế kiến trúc |
| `/bmad-review` | Phản biện tài liệu kế hoạch, không dùng cho code |
| `/bmad` | Hỏi về chính BMAD |

### Skill giao diện, cho repo có web

| Skill | Việc | Bạn gõ hay agent tự gọi |
|---|---|---|
| `/impeccable shape` | Thiết kế một màn hình mới trước khi code | Agent tự gọi, bạn gõ cũng được |
| `/impeccable critique`, `/impeccable audit` | Chấm chất lượng UX, kiểm tra kỹ thuật giao diện | Agent tự gọi, bạn gõ cũng được |
| `/impeccable polish`, `/impeccable clarify`... | Chỉnh cho đẹp, viết lại chữ trên màn hình | Bạn gõ |
| `/web-design-guidelines` | Soát theo bộ luật giao diện web của Vercel | Agent tự gọi, bạn gõ cũng được |
| `/playwright-cli` | Mở trang thật, chụp màn hình | Agent tự gọi |
| `/vercel-react-best-practices` | Luật tối ưu tốc độ React | Agent tự gọi, chỉ có khi repo dùng React |
| `/shadcn`, `/assistant-ui`, `/primitives`, `/runtime`, `/update` | Dùng đúng thư viện tương ứng | Agent tự gọi, chỉ có khi repo dùng thư viện đó |

**Thiết kế thì dùng cái nào?** Một màn hình: `/impeccable shape`. Việc lớn đang làm theo BMAD: `/bmad-agent-ux-designer`. Không dùng cả hai cho cùng một màn hình.

Các skill chia ticket, code và review code của BMAD cố ý không cài, vì đã có OpenSpec và Superpowers.

---

## 11. Tra cứu: lệnh trên terminal

**Bạn có thể bỏ qua phần này.** Gõ `sdd-kit` là mở lại đúng menu lúc cài. Các lệnh dưới đây chỉ là cách viết tắt, dành cho ai không muốn bấm menu:

| Lệnh | Việc |
|---|---|
| `sdd-kit setup ~/du-an` | Cài, cập nhật, hoặc tải lại skill sau khi clone repo về máy khác. Chạy lại sau khi `git pull` có đổi `skills-lock.json`, vì git không mang theo skill |
| `sdd-kit setup ~/du-an --bmad` | Như trên, và cài BMAD trong project |
| `sdd-kit setup ~/du-an --no-bmad` | Như trên, và gỡ BMAD khỏi project. Giữ tài liệu đã viết |
| `sdd-kit setup ~/du-an --ui` | Như trên, và cài bộ skill giao diện cho mọi repo ghi trong lệnh, kể cả repo kit không tự nhận ra là web |
| `sdd-kit doctor ~/du-an` | Kiểm tra repo có khớp với kit không |
| `sdd-kit uninstall ~/du-an` | Gỡ. Giữ lại spec và change của bạn |
| `sdd-kit planning <thư mục> --repo ~/du-an` | Tạo thư mục kế hoạch BMAD |

Thêm `--agent <id>` để cài cho agent khác, `--global` để dùng chung cho cả máy. Id lấy từ [skills CLI](https://github.com/vercel-labs/skills).

**Kit không ghi đè và không xóa thứ nó không tạo ra**: skill trùng tên từ nguồn khác, skill bạn sửa tay, `openspec/` có sẵn. Skill nào kit từng cài mà nay bỏ thì `setup` tự gỡ.

| Agent | Tình trạng |
|---|---|
| Claude Code, omp, Antigravity | Đã thử, thấy đủ skill |
| Hermes | Bộ nạp skill thấy đủ. Cài theo project thì kit tự chạy `hermes skills trust` |
| Codex, OpenCode, Cursor, Gemini CLI, Copilot | Có trong menu, chưa thử trên máy thật |

---

## 12. Bảo trì kit

Phần này chỉ cần khi muốn nâng phiên bản hoặc sửa chính bộ kit.

### Kit ghép từ đâu

| Bộ | Lo phần |
|---|---|
| [OpenSpec](https://github.com/Fission-AI/OpenSpec) | Change và spec |
| [Superpowers](https://github.com/obra/superpowers) | Lập kế hoạch, code, test, debug, review |
| [Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) | Bài học |
| [mattpocock](https://github.com/mattpocock/skills) | Việc lớn, cải thiện kiến trúc, giải thích lại, viết tài liệu cho agent |
| [Anthropic](https://github.com/anthropics/knowledge-work-plugins) | Soát số liệu |
| [super-board](https://github.com/EricTechPro/super-board) | Soát bảo mật, chuẩn viết |
| [pstack](https://github.com/michael-denyer/pstack-claude) | Tìm chỗ bị ảnh hưởng. Đây là bản chuyển từ [bản gốc của Cursor](https://github.com/cursor/plugins/tree/main/pstack), để agent tự gọi được |
| [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) | PRD và kiến trúc, chỉ khi bạn chọn |

Repo có giao diện web thì thêm [impeccable](https://github.com/pbakaus/impeccable), [Vercel](https://github.com/vercel-labs/agent-skills), [Playwright CLI](https://github.com/microsoft/playwright-cli), [shadcn](https://github.com/shadcn-ui/ui) và [assistant-ui](https://github.com/assistant-ui/skills).

Kit không chứa skill của các bộ này. Nó ghim phiên bản trong `versions.json`, và thêm 7 skill của riêng nó: `tnkit-start`, `tnkit-plan`, `tnkit-execute`, `tnkit-finish`, `tnkit-ship`, `tnkit-writing`, `tnkit-help`. Cách chạy song song của `tnkit-execute` học từ [`implement-spec`](https://github.com/mattpocock/skills/blob/main/skills/engineering/implement-spec/SKILL.md) của Matt Pocock.

### Khi các bộ ra bản mới

Mỗi thứ Hai, GitHub Actions thử bản mới, chạy test rồi mở một issue báo kết quả. Nó không tự nâng. Muốn nâng:

```bash
cd ~/tungnx-sdd-kit
sdd-kit upstream check                 # có gì mới
sdd-kit upstream bump superpowers      # nâng một bộ
python3 -m unittest discover tests     # các chỗ nối còn chạy không
git commit -am "🔧 [chore] upstream: bump superpowers" && git push
sdd-kit setup ~/du-an                   # cập nhật từng repo
```

Test hỏng nghĩa là bản mới làm gãy chỗ nối: sửa `overlay/` hoặc `skills/`, hoặc ở lại bản cũ.

### Sửa ở đâu

| Muốn sửa | File |
|---|---|
| Luật chung cho các repo | `templates/agents-repo.md` |
| Định dạng `tasks.md` | `overlay/`, rồi chạy `sdd-kit upstream bump`. Không sửa tay `openspec-schema/` |
| Thêm, bớt skill | Danh sách `skills` trong `versions.json`. Bớt thì ghi thêm vào `DROPPED` trong `bin/sdd-kit`, để `setup` gỡ nó khỏi các repo |
| Chuẩn viết commit, PR, ticket | `skills/tnkit-writing/`. Bảng emoji có thêm ở `templates/agents-repo.md` |
| Merge và deploy | `skills/tnkit-ship/` |
| Cách chọn workflow, lập kế hoạch, chạy song song, kết thúc | `skills/` |
| Cách đưa lệnh cho bước sau, khi nào khuyên dùng cách chạy nào | `templates/agents-repo.md` |

Luật riêng của một repo để ở `AGENTS.md` của repo đó, ngoài khối `sdd-kit`. Không đưa nội dung nội bộ hay PRD vào kit.

---

## Giấy phép

Repo để tham khảo và sử dụng, không nhận đóng góp. Bạn được tự do clone, dùng và sửa bản của mình theo giấy phép [MIT](LICENSE).

`openspec-schema/` được tạo từ [OpenSpec](https://github.com/Fission-AI/OpenSpec), giữ [giấy phép MIT gốc](licenses/OpenSpec.txt). `skills/tnkit-writing/` phỏng theo [super-board](https://github.com/EricTechPro/super-board), giữ [giấy phép MIT gốc](skills/tnkit-writing/LICENSE). Ghi chú về GitHub trong `skills/tnkit-start/references/` phỏng theo [mattpocock/skills](https://github.com/mattpocock/skills), giữ [giấy phép MIT gốc](licenses/mattpocock.txt). Các bộ skill khác được tải từ repo gốc lúc cài và theo giấy phép riêng của từng bộ.

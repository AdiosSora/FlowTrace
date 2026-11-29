using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;
namespace TestEvidenceStudio;

/// <summary>ミニコントローラーに表示する「現在の試験」の情報。画面側（mini74.js）から届く値をまとめたもの。</summary>
internal sealed record MiniStatus(
    string Label, string No, string Action, string Check, string CheckResult, int CheckNo, int CheckCount,
    int Evidence, bool EvidenceOk, int Done, int Total, string Status, string Guide, string Reason, string Shortcut,
    bool CanOK, bool CanJudge, bool CanPrev, bool CanNext);

/// <summary>
/// 試験対象の画面を操作しながら使う小さな操作盤。常に手前に表示し、フォーカスを奪わない。
/// 上部の帯に試験番号と全体の進み具合、中央に操作と今の確認、下にボタン。
/// 「最小表示」では帯と主なボタンだけの細長い表示にする。
/// </summary>
internal sealed class MiniForm : Form
{
    private static readonly Color Navy = Color.FromArgb(18, 48, 78);
    private static readonly Color Primary = Color.FromArgb(47, 109, 181);
    private static readonly Color Accent = Color.FromArgb(61, 155, 240);
    private static readonly Color Surface = Color.White;
    private static readonly Color Bg = Color.FromArgb(243, 245, 248);
    private static readonly Color Line = Color.FromArgb(220, 226, 233);
    private static readonly Color Ink = Color.FromArgb(30, 43, 56);
    private static readonly Color Ink2 = Color.FromArgb(79, 93, 107);
    private static readonly Color Ok = Color.FromArgb(46, 125, 79);
    private static readonly Color Ng = Color.FromArgb(192, 57, 43);
    private static readonly Color Hold = Color.FromArgb(183, 121, 31);
    private static readonly Color WarnBg = Color.FromArgb(255, 245, 205);
    private const int FullWidth = 400, FullHeight = 330, CompactHeight = 96;

    private readonly Panel header = new() { Dock = DockStyle.Top, Height = 46 };
    private readonly Label numberLabel = new() { AutoSize = false, ForeColor = Color.White, Font = new Font("Yu Gothic UI", 12, FontStyle.Bold), TextAlign = ContentAlignment.MiddleLeft };
    private readonly Label progressLabel = new() { AutoSize = false, ForeColor = Color.FromArgb(190, 214, 238), Font = new Font("Yu Gothic UI", 9), TextAlign = ContentAlignment.MiddleRight };
    private readonly Label actionLabel = new() { AutoEllipsis = true, Dock = DockStyle.Top, Height = 44, ForeColor = Ink, Font = new Font("Yu Gothic UI", 10.5f, FontStyle.Bold), Padding = new Padding(12, 6, 12, 0) };
    private readonly Label checkLabel = new() { AutoEllipsis = true, Dock = DockStyle.Top, Height = 42, ForeColor = Ink, Font = new Font("Yu Gothic UI", 9.5f), Padding = new Padding(12, 4, 12, 4) };
    private readonly Label noticeLabel = new() { AutoEllipsis = true, Dock = DockStyle.Bottom, Height = 24, ForeColor = Ink2, Font = new Font("Yu Gothic UI", 8.5f), Padding = new Padding(12, 0, 12, 0), TextAlign = ContentAlignment.MiddleLeft };
    private readonly FlowLayoutPanel mainRow = Row(), judgeRow = Row(), navRow = Row(), moreRow = Row();
    private readonly Button captureButton, editButton, clipButton, okButton, ngButton, holdButton, prevButton, nextButton, checkButton, pendingButton, transitionButton, phaseButton, sqlButton, moreButton, compactButton;
    private readonly ToolTip tip = new();
    private MiniStatus? status;
    private bool canOK, canJudge, canPrev, canNext, busy = true, compact, showMore;
    private double progressRatio;
    private readonly Panel capturePrompt45 = new() { Dock = DockStyle.Top, Height = 156, Visible = false, BackColor = WarnBg };
    private readonly Label captureText45 = new() { Dock = DockStyle.Fill, Padding = new Padding(12, 8, 12, 4) };
    private readonly FlowLayoutPanel captureAnswers45 = new() { Dock = DockStyle.Bottom, Height = 44 };
    private Action<bool>? captureAnswer45;
    private string captureNotice45 = "";
    private bool hasCapturePrompt45;

    public MiniForm(Action capture, Action edit, Action clip, Action show, Action hide, Action<string> command, Action transition)
    {
        Text = "FlowTrace · ミニ操作"; Icon = AppIcon.Load(); TopMost = true; ShowInTaskbar = false; FormBorderStyle = FormBorderStyle.FixedToolWindow;
        AutoScaleMode = AutoScaleMode.Dpi; ClientSize = new Size(FullWidth, FullHeight); StartPosition = FormStartPosition.Manual; BackColor = Bg;
        Font = new Font("Yu Gothic UI", 9);
        var area = Screen.FromPoint(Cursor.Position).WorkingArea; Location = new Point(Math.Max(area.Left, area.Right - FullWidth - 24), area.Top + 24);

        header.BackColor = Navy;
        header.Paint += PaintHeader;
        header.DoubleClick += (_, _) => ToggleCompact();
        numberLabel.SetBounds(40, 4, 200, 32); progressLabel.SetBounds(FullWidth - 150, 4, 110, 32);
        numberLabel.DoubleClick += (_, _) => ToggleCompact();
        compactButton = HeaderButton("▁", "最小表示に切り替え（帯をダブルクリックでも切り替え）", ToggleCompact);
        compactButton.SetBounds(FullWidth - 36, 8, 28, 28);
        header.Controls.AddRange(new Control[] { numberLabel, progressLabel, compactButton });

        captureButton = Add(mainRow, "撮影  F8", 116, capture, Primary, Color.White);
        editButton = Add(mainRow, "撮影＋編集", 104, edit);
        clipButton = Add(mainRow, "貼付", 70, clip);
        showButton = Add(mainRow, "本体へ", 80, show);
        okButton = Add(judgeRow, "OK", 92, () => command("OK"), Ok, Color.White);
        ngButton = Add(judgeRow, "NG", 92, () => command("NG"), Surface, Ng);
        holdButton = Add(judgeRow, "保留", 92, () => command("保留"), Surface, Hold);
        checkButton = Add(judgeRow, "次の確認", 92, () => command("checkNext"));
        prevButton = Add(navRow, "◀ 前の試験", 108, () => command("prev"));
        nextButton = Add(navRow, "次の試験 ▶", 108, () => command("next"));
        pendingButton = Add(navRow, "未判定へ", 84, () => command("pending26"));
        moreButton = Add(navRow, "その他", 72, ToggleMore);
        transitionButton = Add(moreRow, "遷移先を撮影", 112, transition);
        phaseButton = Add(moreRow, "次の工程", 88, () => command("phaseNext"));
        sqlButton = Add(moreRow, "SQLコピー", 92, () => command("sql"));
        Add(moreRow, "隠す", 68, () => { CancelCapturePrompt45(); hide(); });

        var body = new Panel { Dock = DockStyle.Fill, BackColor = Bg, Padding = new Padding(8, 0, 8, 4) };
        var stack = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, WrapContents = false, BackColor = Bg, Margin = Padding.Empty };
        foreach (var row in new[] { mainRow, judgeRow, navRow, moreRow }) stack.Controls.Add(row);
        body.Controls.Add(stack);
        capturePrompt45.Controls.Add(captureText45); capturePrompt45.Controls.Add(captureAnswers45);
        Add(captureAnswers45, "登録する", 112, () => captureAnswer45?.Invoke(true), Primary, Color.White);
        Add(captureAnswers45, "キャンセル", 112, () => captureAnswer45?.Invoke(false));
        Controls.Add(body); Controls.Add(noticeLabel); Controls.Add(capturePrompt45); Controls.Add(checkLabel); Controls.Add(actionLabel); Controls.Add(header);
        actionLabel.BackColor = Surface; checkLabel.BackColor = Surface;
        moreRow.Visible = false;
        numberLabel.Text = "試験を選んでください"; noticeLabel.Text = "本体で試験実施を開くと、ここに現在の試験が出ます";
        SetBusy(true);
        FormClosing += (_, e) => { if (e.CloseReason == CloseReason.UserClosing) { e.Cancel = true; CancelCapturePrompt45(); Hide(); } };
    }

    private bool placed;
    /// <summary>最初に表示するときだけ、本体の窓があるモニターの右上に置く（その後は利用者が動かした位置を保つ）</summary>
    public void PlaceNear(Rectangle ownerBounds)
    {
        if (placed) return;
        placed = true;
        var area = Screen.FromRectangle(ownerBounds).WorkingArea;
        Location = new Point(Math.Max(area.Left, area.Right - Width - 24), area.Top + 24);
    }

    private static FlowLayoutPanel Row() => new() { AutoSize = true, WrapContents = false, Margin = new Padding(0, 4, 0, 0), BackColor = Color.Transparent };

    private Button Add(FlowLayoutPanel row, string text, int width, Action action, Color? back = null, Color? fore = null)
    {
        var b = new Button { Text = text, Width = width, Height = 36, Margin = new Padding(2), FlatStyle = FlatStyle.Flat, BackColor = back ?? Surface, ForeColor = fore ?? Ink, Font = back.HasValue && back != Surface ? ButtonBold : ButtonRegular, Cursor = Cursors.Hand };
        b.FlatAppearance.BorderColor = back.HasValue && back != Surface ? back.Value : Line;
        b.FlatAppearance.MouseOverBackColor = ControlPaint.Light(b.BackColor, 0.15f);
        b.AccessibleName = text; tip.SetToolTip(b, text);
        b.Tag = (b.BackColor, b.ForeColor);
        b.EnabledChanged += (_, _) => Restyle(b);
        b.Click += (_, _) => action();
        row.Controls.Add(b);
        return b;
    }

    private static readonly Font ButtonBold = new("Yu Gothic UI", 9.5f, FontStyle.Bold), ButtonRegular = new("Yu Gothic UI", 9.5f, FontStyle.Regular);
    private static readonly Color DisabledBack = Color.FromArgb(236, 239, 243);
    private static readonly Color DisabledFore = Color.FromArgb(160, 170, 180);
    private static void Restyle(Button b)
    {
        if (b.Tag is not ValueTuple<Color, Color> normal) return;
        b.BackColor = b.Enabled ? normal.Item1 : DisabledBack;
        b.ForeColor = b.Enabled ? normal.Item2 : DisabledFore;
        b.FlatAppearance.BorderColor = b.Enabled && normal.Item1 != Surface ? normal.Item1 : Line;
    }

    // 次にやる1手を強調する（強調の色を通常色として覚え直し、押せない間は灰色のまま）
    private static void Emphasize(Button b, bool on, Color back, Color fore, Color offBack, Color offFore)
    {
        b.Tag = on ? (back, fore) : (offBack, offFore);
        b.Font = on ? ButtonBold : ButtonRegular; // 毎回 Font を作らない（GDI の資源を増やさないため）
        Restyle(b);
    }

    private Button HeaderButton(string text, string hint, Action action)
    {
        var b = new Button { Text = text, FlatStyle = FlatStyle.Flat, ForeColor = Color.White, BackColor = Navy, Font = new Font("Segoe UI", 9, FontStyle.Bold), Cursor = Cursors.Hand, TabStop = false };
        b.FlatAppearance.BorderSize = 0; b.FlatAppearance.MouseOverBackColor = Color.FromArgb(36, 72, 108);
        tip.SetToolTip(b, hint); b.AccessibleName = hint; b.Click += (_, _) => action();
        return b;
    }

    // 帯：左にロゴ、下端に全体の進捗バー
    private void PaintHeader(object? sender, PaintEventArgs e)
    {
        var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias;
        DrawLogo(g, new Rectangle(10, 10, 24, 24));
        var bar = new Rectangle(0, header.Height - 4, header.Width, 4);
        using var track = new SolidBrush(Color.FromArgb(36, 72, 108)); g.FillRectangle(track, bar);
        using var fill = new SolidBrush(Accent); g.FillRectangle(fill, new Rectangle(0, bar.Y, (int)(bar.Width * progressRatio), bar.Height));
    }

    private static void DrawLogo(Graphics g, Rectangle r)
    {
        float s = r.Width / 64f;
        PointF P(float x, float y) => new(r.X + x * s, r.Y + y * s);
        using (var dot = new Pen(Color.FromArgb(124, 196, 250), Math.Max(1.5f, 3 * s)) { DashStyle = DashStyle.Dot })
        {
            g.DrawLines(dot, new[] { P(14, 14), P(34, 14), P(34, 32) });
            g.DrawLines(dot, new[] { P(14, 14), P(14, 50), P(34, 50) });
            g.DrawLines(dot, new[] { P(34, 32), P(34, 50), P(50, 50) });
        }
        using var fill = new SolidBrush(Color.FromArgb(14, 42, 71));
        using var border = new Pen(Accent, Math.Max(1.5f, 3 * s));
        foreach (var (x, y) in new[] { (7f, 7f), (27f, 25f), (43f, 43f) })
        {
            var box = new RectangleF(r.X + x * s, r.Y + y * s, 14 * s, 14 * s);
            using var path = Rounded(box, 4 * s);
            g.FillPath(fill, path); g.DrawPath(border, path);
        }
    }

    private static GraphicsPath Rounded(RectangleF r, float radius)
    {
        var p = new GraphicsPath(); float d = radius * 2;
        p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
        p.CloseFigure(); return p;
    }

    private void ToggleCompact()
    {
        compact = !compact;
        actionLabel.Visible = checkLabel.Visible = judgeRow.Visible = navRow.Visible = !compact;
        noticeLabel.Visible = true;
        moreRow.Visible = !compact && showMore;
        if (compact)
        {
            // 最小表示：撮影・OK・NG・保留・次の試験だけを1行に並べる
            mainRow.Controls.Clear();
            foreach (var b in new[] { captureButton, okButton, ngButton, holdButton, nextButton }) mainRow.Controls.Add(b);
            captureButton.Width = 96; okButton.Width = ngButton.Width = holdButton.Width = 64; nextButton.Width = 82;
        }
        else
        {
            mainRow.Controls.Clear(); judgeRow.Controls.Clear(); navRow.Controls.Clear();
            captureButton.Width = 116; okButton.Width = ngButton.Width = holdButton.Width = 92; nextButton.Width = 108;
            mainRow.Controls.AddRange(new Control[] { captureButton, editButton, clipButton });
            AddShowButton();
            judgeRow.Controls.AddRange(new Control[] { okButton, ngButton, holdButton, checkButton });
            navRow.Controls.AddRange(new Control[] { prevButton, nextButton, pendingButton, moreButton });
        }
        compactButton.Text = compact ? "▢" : "▁";
        tip.SetToolTip(compactButton, compact ? "通常表示に戻す" : "最小表示に切り替え（帯をダブルクリックでも切り替え）");
        SizeForNotice45();
    }

    private Button? showButton;
    private void AddShowButton()
    {
        if (showButton != null && !mainRow.Controls.Contains(showButton)) mainRow.Controls.Add(showButton);
    }

    private void ToggleMore()
    {
        showMore = !showMore;
        moreRow.Visible = showMore && !compact;
        moreButton.Text = showMore ? "閉じる" : "その他";
        SizeForNotice45();
    }

    protected override bool ShowWithoutActivation => true;
    protected override CreateParams CreateParams { get { var p = base.CreateParams; p.ExStyle |= 0x08000000; return p; } }
    protected override void WndProc(ref Message m) { if (m.Msg == 0x0021) { m.Result = (IntPtr)3; return; } base.WndProc(ref m); }

    public void UpdateStatus(MiniStatus s)
    {
        status = s;
        bool hasCase = !string.IsNullOrEmpty(s.No) || s.CanJudge;
        numberLabel.Text = hasCase ? (string.IsNullOrEmpty(s.No) ? "現在の試験" : s.No) : "試験を選んでください";
        progressLabel.Text = s.Total > 0 ? $"判定済み {s.Done} / {s.Total}" : "";
        progressRatio = s.Total > 0 ? Math.Clamp((double)s.Done / s.Total, 0, 1) : 0;
        actionLabel.Text = hasCase ? (string.IsNullOrEmpty(s.Action) ? s.Label : s.Action) : "本体で試験実施を開いてください";
        string result = string.IsNullOrEmpty(s.CheckResult) ? "未判定" : s.CheckResult;
        string position = s.CheckCount > 0 ? $"確認 {s.CheckNo}/{s.CheckCount}　" : "";
        string evidence = s.CheckCount > 0 ? $"　証跡 {s.Evidence}{(s.EvidenceOk ? "" : "・不足")}" : "";
        checkLabel.Text = string.IsNullOrEmpty(s.Check) ? "確認観点はありません" : $"{position}{s.Check}\n［{result}］{evidence}";
        checkLabel.BackColor = hasCase && !s.EvidenceOk && string.IsNullOrEmpty(s.CheckResult) ? WarnBg : Surface;
        checkLabel.ForeColor = s.CheckResult switch { "OK" => Ok, "NG" => Ng, "保留" => Hold, _ => Ink };
        noticeLabel.Text = string.IsNullOrEmpty(captureNotice45) ? string.Join("  ·  ", new[] { s.Reason, s.Shortcut }.Where(t => !string.IsNullOrWhiteSpace(t))) : captureNotice45;
        tip.SetToolTip(actionLabel, actionLabel.Text); tip.SetToolTip(checkLabel, checkLabel.Text);
        tip.SetToolTip(okButton, s.CanOK ? "期待どおり（OK）" : "証跡の条件または入力内容を確認してください");
        tip.SetToolTip(ngButton, "期待と違う（理由を入力）"); tip.SetToolTip(holdButton, "判断を保留（理由を入力）");
        // 次にやる1手を強調：証跡が足りなければ撮影、そろっていれば OK
        bool judged = s.Status is "OK" or "NG" or "保留";
        bool needEvidence = hasCase && !s.EvidenceOk && string.IsNullOrEmpty(s.CheckResult);
        Emphasize(captureButton, needEvidence, Primary, Color.White, Surface, Ink);
        Emphasize(okButton, hasCase && !needEvidence && string.IsNullOrEmpty(s.CheckResult), Ok, Color.White, Surface, Ok);
        Emphasize(nextButton, judged, Primary, Color.White, Surface, Ink);
        canOK = s.CanOK; canJudge = s.CanJudge; canPrev = s.CanPrev; canNext = s.CanNext;
        header.Invalidate();
        SetBusy(busy);
    }

    public void SetNotice(string text)
    {
        captureNotice45 = text; noticeLabel.Text = text;
        noticeLabel.AutoEllipsis = false;
        noticeLabel.Height = Math.Max(24, TextRenderer.MeasureText(text, noticeLabel.Font, new Size(FullWidth - 24, int.MaxValue), TextFormatFlags.WordBreak).Height + 8);
        SizeForNotice45();
    }

    public void SetCapturePrompt(string text, Action<bool> answer)
    {
        captureText45.Text = text; captureAnswer45 = answer;
        hasCapturePrompt45 = !string.IsNullOrEmpty(text);
        capturePrompt45.Visible = hasCapturePrompt45;
        capturePrompt45.Height = TextRenderer.MeasureText(text, captureText45.Font, new Size(FullWidth - 24, int.MaxValue), TextFormatFlags.WordBreak).Height + 64;
        SizeForNotice45();
    }

    private void CancelCapturePrompt45()
    {
        if (!hasCapturePrompt45) return;
        var answer = captureAnswer45;
        hasCapturePrompt45 = false;
        captureAnswer45 = null;
        capturePrompt45.Visible = false;
        SizeForNotice45();
        answer?.Invoke(false);
    }

    private void SizeForNotice45()
    {
        ClientSize = new Size(FullWidth, (compact ? CompactHeight + noticeLabel.Height : FullHeight + (showMore ? 40 : 0) + noticeLabel.Height - 24) + (hasCapturePrompt45 ? capturePrompt45.Height : 0));
        var area = Screen.FromControl(this).WorkingArea;
        if (Bottom > area.Bottom) Top = Math.Max(area.Top, area.Bottom - Height);
    }

    public void SetBusy(bool value)
    {
        busy = value;
        captureButton.Enabled = editButton.Enabled = clipButton.Enabled = transitionButton.Enabled = phaseButton.Enabled = sqlButton.Enabled = checkButton.Enabled = !value;
        okButton.Enabled = !value && canOK; ngButton.Enabled = holdButton.Enabled = !value && canJudge;
        pendingButton.Enabled = !value; prevButton.Enabled = !value && canPrev; nextButton.Enabled = !value && canNext;
    }

    protected override void Dispose(bool disposing) { if (disposing) tip.Dispose(); base.Dispose(disposing); }
}

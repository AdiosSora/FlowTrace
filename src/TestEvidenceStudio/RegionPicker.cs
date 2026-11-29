using System.Drawing;
using System.Drawing.Drawing2D;

namespace TestEvidenceStudio;

/// <summary>
/// v0.75 段階6: 範囲を指定した撮影。マウスのあるモニターを先に撮って止めた絵を全面に出し、ドラッグで囲んだ部分を切り出す。
/// 止めた絵の上で選ぶので、選んでいる間に画面が動いても、押した瞬間の内容が残る。Esc か右クリックでやめる。
/// 1つのモニターの中だけを扱う（モニターごとに拡大率が違うと、座標がずれるため）。
/// </summary>
internal sealed class RegionPicker : Form
{
    private const int MinSize = 8;
    private readonly Bitmap frozen;
    private Point? start;
    private Rectangle selection;
    public Rectangle Selected { get; private set; }

    public RegionPicker(Bitmap frozen, Rectangle bounds)
    {
        this.frozen = frozen;
        FormBorderStyle = FormBorderStyle.None;
        StartPosition = FormStartPosition.Manual;
        Bounds = bounds;
        TopMost = true;
        ShowInTaskbar = false;
        KeyPreview = true;
        Cursor = Cursors.Cross;
        DoubleBuffered = true;
        Text = "撮影する範囲を選ぶ";
        KeyDown += (_, e) => { if (e.KeyCode == Keys.Escape) { DialogResult = DialogResult.Cancel; Close(); } };
        MouseDown += (_, e) =>
        {
            if (e.Button == MouseButtons.Right) { DialogResult = DialogResult.Cancel; Close(); return; }
            if (e.Button == MouseButtons.Left) { start = e.Location; selection = Rectangle.Empty; Capture = true; }
        };
        MouseMove += (_, e) => { if (start is Point s) { selection = Normalize(s, e.Location); Invalidate(); } };
        MouseUp += (_, e) =>
        {
            if (e.Button != MouseButtons.Left || start is null) return;
            start = null; Capture = false;
            if (selection.Width < MinSize || selection.Height < MinSize) { selection = Rectangle.Empty; Invalidate(); return; }
            Selected = selection; DialogResult = DialogResult.OK; Close();
        };
        Shown += (_, _) => { Activate(); Focus(); };
    }

    private static Rectangle Normalize(Point a, Point b) =>
        Rectangle.FromLTRB(Math.Min(a.X, b.X), Math.Min(a.Y, b.Y), Math.Max(a.X, b.X), Math.Max(a.Y, b.Y));

    protected override void OnPaint(PaintEventArgs e)
    {
        var g = e.Graphics;
        g.InterpolationMode = InterpolationMode.NearestNeighbor;
        g.DrawImageUnscaled(frozen, 0, 0);
        // 選んでいない部分を暗くし、選んだ部分は元の明るさで見せる
        using (var shade = new SolidBrush(Color.FromArgb(110, 0, 0, 0)))
        using (var outside = new Region(ClientRectangle))
        {
            if (!selection.IsEmpty) outside.Exclude(selection);
            g.FillRegion(shade, outside);
        }
        if (!selection.IsEmpty)
        {
            using var pen = new Pen(Color.FromArgb(61, 155, 240), 2);
            g.DrawRectangle(pen, selection);
            DrawLabel(g, $"{selection.Width} × {selection.Height}", new Point(selection.Left, Math.Max(0, selection.Top - 26)));
        }
        DrawLabel(g, "ドラッグで撮影する範囲を囲んでください（Esc でやめる）", new Point(16, 16));
    }

    private void DrawLabel(Graphics g, string text, Point at)
    {
        using var font = new Font("Yu Gothic UI", 11, FontStyle.Bold);
        var size = g.MeasureString(text, font);
        var box = new RectangleF(at.X, at.Y, size.Width + 12, size.Height + 4);
        using var back = new SolidBrush(Color.FromArgb(220, 18, 48, 78));
        g.FillRectangle(back, box);
        g.DrawString(text, font, Brushes.White, at.X + 6, at.Y + 2);
    }

    /// <summary>マウスのあるモニターで範囲を選ばせ、選んだ部分の画像を返す。やめたときは null。</summary>
    public static (Bitmap image, Rectangle area)? Pick()
    {
        var screen = Screen.FromPoint(Cursor.Position).Bounds;
        using var frozen = NativeCapture.CaptureArea(screen);
        using var picker = new RegionPicker(frozen, screen);
        if (picker.ShowDialog() != DialogResult.OK) return null;
        var r = Rectangle.Intersect(picker.Selected, new Rectangle(Point.Empty, frozen.Size));
        if (r.Width < MinSize || r.Height < MinSize) return null;
        var image = frozen.Clone(r, frozen.PixelFormat);
        return (image, new Rectangle(screen.X + r.X, screen.Y + r.Y, r.Width, r.Height));
    }
}

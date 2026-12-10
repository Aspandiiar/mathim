import type { Job } from '@/lib/api'

export const SAMPLE_VIDEO_URL =
  'https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4'

const THUMBNAILS: { match: RegExp; url: string }[] = [
  { match: /pythag|triangle|hypotenuse/i, url: '/thumbnails/pythagorean.png' },
  { match: /deriv|slope|tangent|calculus|limit/i, url: '/thumbnails/derivative.png' },
  { match: /fourier|wave|series|frequency/i, url: '/thumbnails/fourier.png' },
  { match: /eigen|matrix|linear|vector|transform/i, url: '/thumbnails/eigenvectors.png' },
  { match: /euler|complex|imaginary|circle|\be\^/i, url: '/thumbnails/euler.png' },
]

export function pickThumbnail(prompt: string) {
  const hit = THUMBNAILS.find((t) => t.match.test(prompt))
  if (hit) return hit.url
  const index = [...prompt].reduce((sum, ch) => sum + ch.charCodeAt(0), 0) % THUMBNAILS.length
  return THUMBNAILS[index].url
}

function toClassName(prompt: string) {
  const words = prompt
    .replace(/[^a-zA-Z0-9 ]/g, ' ')
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 4)
    .map((w) => w[0].toUpperCase() + w.slice(1).toLowerCase())
  return (words.join('') || 'Explainer') + 'Scene'
}

export function buildMockCode(prompt: string) {
  const title = prompt.replace(/"/g, '\\"')
  return `from manim import *


class ${toClassName(prompt)}(Scene):
    """Auto-generated explainer: ${title}"""

    def construct(self):
        title = Text("${title}", font_size=44).to_edge(UP)
        self.play(Write(title))

        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[-2, 4, 1],
            x_length=8,
            y_length=5,
            axis_config={"color": GREY_B},
        ).shift(DOWN * 0.5)
        self.play(Create(axes), run_time=1.5)

        curve = axes.plot(lambda x: 0.3 * x**3 - x + 1, color=BLUE_C)
        self.play(Create(curve), run_time=2)

        t = ValueTracker(-2)
        dot = always_redraw(
            lambda: Dot(axes.i2gp(t.get_value(), curve), color=YELLOW)
        )
        tangent = always_redraw(
            lambda: axes.get_secant_slope_group(
                t.get_value(), curve, dx=0.01,
                secant_line_color=GOLD, secant_line_length=4,
            )
        )
        self.play(FadeIn(dot), Create(tangent))
        self.play(t.animate.set_value(2), run_time=4, rate_func=smooth)

        caption = MathTex(r"f'(x) = \\lim_{h \\to 0} \\frac{f(x+h) - f(x)}{h}")
        caption.next_to(axes, DOWN)
        self.play(Write(caption))
        self.wait(2)
`
}

const daysAgo = (days: number, hours = 0) =>
  new Date(Date.now() - (days * 24 + hours) * 3600 * 1000).toISOString()

const seed = (
  id: string,
  prompt: string,
  createdAt: string,
  renderTimeSec: number,
  attempt = 1,
): Job => ({
  id,
  prompt,
  status: 'done',
  attempt,
  videoUrl: SAMPLE_VIDEO_URL,
  thumbnailUrl: pickThumbnail(prompt),
  code: buildMockCode(prompt),
  renderTimeSec,
  createdAt,
})

export const SEED_JOBS: Job[] = [
  seed('pyth01', 'Pythagorean theorem', daysAgo(0, 3), 41),
  seed('eigen1', 'Eigenvectors', daysAgo(1, 2), 63, 2),
  seed('four01', 'Fourier series', daysAgo(2, 5), 88),
  {
    id: 'taylr1',
    prompt: 'Taylor series of sin(x) converging term by term',
    status: 'failed',
    attempt: 2,
    code: buildMockCode('Taylor series of sin(x)'),
    error:
      "We couldn't render this scene after a couple of attempts — Manim hit a layout error it couldn't fix automatically.",
    createdAt: daysAgo(3, 1),
  },
  seed('euler1', 'Euler’s identity on the unit circle', daysAgo(5, 7), 52),
]

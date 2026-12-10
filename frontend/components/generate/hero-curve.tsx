const CURVE =
  'M 20 150 C 120 150, 160 30, 260 40 S 400 160, 500 120 S 640 20, 780 60'

/**
 * Decorative Manim-style scene: axes, a curve that "draws itself",
 * and a dot riding the curve with its amber tangent line.
 */
export function HeroCurve() {
  return (
    <svg
      viewBox="0 0 800 180"
      aria-hidden="true"
      className="h-28 w-full overflow-visible sm:h-36"
      preserveAspectRatio="xMidYMid meet"
    >
      <g className="stroke-muted-foreground/30" strokeWidth="1">
        <line x1="10" y1="170" x2="790" y2="170" />
        <line x1="20" y1="10" x2="20" y2="176" />
        {Array.from({ length: 13 }, (_, i) => (
          <line key={i} x1={80 + i * 60} y1="166" x2={80 + i * 60} y2="174" />
        ))}
      </g>
      <text x="34" y="22" className="fill-muted-foreground/70 font-mono text-[13px]">
        f(x)
      </text>

      <path
        id="hero-curve"
        d={CURVE}
        fill="none"
        strokeWidth="3"
        strokeLinecap="round"
        pathLength={1000}
        className="animate-draw stroke-primary"
        style={{ ['--path-length' as string]: 1000 }}
      />

      <g className="motion-reduce:hidden">
        <g opacity="0">
          <animate attributeName="opacity" from="0" to="1" begin="2.2s" dur="0.4s" fill="freeze" />
          <animateMotion dur="7s" begin="2.2s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1">
            <mpath href="#hero-curve" />
          </animateMotion>
          <line x1="-70" y1="0" x2="70" y2="0" strokeWidth="2" strokeLinecap="round" className="stroke-amber" />
          <circle r="11" className="fill-amber/20" />
          <circle r="5.5" className="fill-amber" />
        </g>
      </g>
    </svg>
  )
}
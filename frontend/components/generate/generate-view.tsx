import { HeroCurve } from "./hero-curve";

export function GenerateView() {
  return (
    <div className="flex flex-col gap-10 pt-10 sm:pt-16">
      <section aria-labelledby="hero-title" className="mx-auto flex w-full max-w-3xl flex-col gap-8">
        <div className="flex flex-col gap-4 text-center">
          <HeroCurve />
          <h1
            id="hero-title"
            className="text-4xl font-semibold tracking-tight text-balance sm:text-5xl md:text-6xl"
          >
            Any math concept, <span className="text-primary">animated.</span>
          </h1>
          <p className="mx-auto max-w-xl leading-relaxed text-pretty text-muted-foreground sm:text-lg">
            Describe a topic in plain words. Mathim plans the scene, writes the Manim code, and
            renders an explainer video you can watch, share, and remix.
          </p>
        </div>
      </section>
    </div>
  );
}
export default function PageHeader({ eyebrow, title, description }) {
  return (
    <header className="mb-10">
      {eyebrow && (
        <div className="flex items-center gap-2 mb-4">
          <span className="w-8 h-px bg-ember"></span>
          <span className="text-xs uppercase tracking-widest text-ember font-medium">
            {eyebrow}
          </span>
        </div>
      )}
      <h1 className="font-display text-4xl md:text-5xl font-semibold tracking-tight leading-[1.05] mb-3">
        {title}
      </h1>
      {description && (
        <p className="text-stone text-lg max-w-2xl leading-relaxed">{description}</p>
      )}
    </header>
  )
}

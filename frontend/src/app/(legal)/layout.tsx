import Link from "next/link"

import { BrandMark } from "@/components/ui/brand-mark"
import { CONTACT_EMAIL } from "./contact"

export default function LegalLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <div className="flex min-h-dvh flex-col bg-background">
      <header className="flex items-center justify-between gap-4 border-b px-6 py-5 sm:px-10">
        <Link href="/" className="flex items-center gap-2.5" aria-label="Oreag home">
          <BrandMark className="size-8" />
          <span className="text-lg font-bold tracking-[-0.045em] text-foreground">Oreag</span>
        </Link>
        <nav
          aria-label="Legal"
          className="flex items-center gap-4 text-sm font-medium text-muted-foreground sm:gap-5"
        >
          <Link href="/privacy" className="transition-colors hover:text-foreground">
            Privacy
          </Link>
          <Link href="/terms" className="transition-colors hover:text-foreground">
            Terms
          </Link>
          <Link href="/docs" className="transition-colors hover:text-foreground">
            Docs
          </Link>
        </nav>
      </header>

      <main id="main-content" className="flex-1 px-6 py-12 sm:px-10 sm:py-16">
        <article className="prose mx-auto max-w-[68ch] dark:prose-invert prose-h1:text-3xl prose-h1:font-bold prose-h1:tracking-tight prose-h2:mt-10 prose-h2:text-xl prose-h2:font-semibold prose-h2:tracking-tight prose-p:leading-[1.8] prose-p:text-foreground/90 prose-li:my-1 prose-li:text-foreground/90 prose-strong:text-foreground prose-a:font-medium prose-a:text-sky-600 prose-a:underline-offset-2 dark:prose-a:text-sky-400">
          {children}
        </article>
      </main>

      <footer className="border-t px-6 py-6 text-xs text-muted-foreground sm:px-10">
        Questions about these pages? Email{" "}
        <a href={`mailto:${CONTACT_EMAIL}`} className="font-medium text-foreground underline-offset-2 hover:underline">
          {CONTACT_EMAIL}
        </a>
        .
      </footer>
    </div>
  )
}

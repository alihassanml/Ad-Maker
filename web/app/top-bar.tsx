import type { ReactNode } from 'react';

/** The bar at the top of every screen. It spans the whole width: name on the left, actions on the right. */
export default function TopBar({ title, note, children }: { title: string; note?: ReactNode; children?: ReactNode }) {
  return (
    <header className="flex h-16 w-full shrink-0 items-center gap-2 border-b border-line bg-white px-4 sm:px-6">
      <h1 dir="auto" title={title} className="min-w-0 truncate text-xl">{title}</h1>
      {note && <span className="shrink-0 text-sm text-soft">{note}</span>}
      <div className="ml-auto flex shrink-0 items-center gap-2">{children}</div>
    </header>
  );
}

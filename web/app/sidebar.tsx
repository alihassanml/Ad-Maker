'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useEffect, useState } from 'react';
import GpuMeter from './gpu-meter';
import Icon from './icons';

export default function Sidebar() {
  const path = usePathname();
  // The Chat tab goes back to the conversation that was open, so a visit to another tab does not lose it.
  const [chat, setChat] = useState('/');
  const inChat = path === '/' || path.startsWith('/ad/');
  if (inChat && chat !== path) setChat(path);
  // Kept for this browser tab, so a refresh on Gallery or Settings does not lose the conversation either.
  useEffect(() => {
    try {
      if (inChat) sessionStorage.setItem('adChat', path);
      else setChat(sessionStorage.getItem('adChat') ?? '/');
    } catch { /* a blocked store only means the Chat tab starts fresh */ }
  }, [inChat, path]);

  // A deleted chat must not stay behind the Chat tab.
  useEffect(() => {
    const gone = (e: Event) => {
      const href = (e as CustomEvent<string>).detail;
      setChat(now => (now === href ? '/' : now));
      try { if (sessionStorage.getItem('adChat') === href) sessionStorage.removeItem('adChat'); } catch { /* nothing kept */ }
    };
    window.addEventListener('ad-deleted', gone);
    return () => window.removeEventListener('ad-deleted', gone);
  }, []);

  const tabs = [
    { name: 'Chat', icon: 'chat', href: chat, active: inChat },
    { name: 'Gallery', icon: 'gallery', href: '/gallery', active: path === '/gallery' },
    { name: 'Settings', icon: 'settings', href: '/settings', active: path === '/settings' },
  ] as const;

  return (
    <nav aria-label="Main" className="flex flex-col gap-1 bg-ink px-3 py-5 text-white max-sm:flex-row max-sm:p-2">
      <Link href="/" className="px-3 pb-5 text-xl font-semibold max-sm:hidden">Ad Maker</Link>
      {tabs.map(t => (
        <Link key={t.name} href={t.href} aria-current={t.active ? 'page' : undefined}
          className="flex min-h-11 items-center gap-3 rounded-lg px-3 text-white/70 hover:bg-white/10 hover:text-white focus-visible:outline-white aria-[current=page]:bg-white/15 aria-[current=page]:font-semibold aria-[current=page]:text-white max-sm:flex-1 max-sm:justify-center">
          <Icon name={t.icon} />{t.name}
        </Link>
      ))}
      <GpuMeter />
    </nav>
  );
}

'use client';

import Link from 'next/link';
import { useRef } from 'react';
import { Pause, Play } from 'lucide-react';
import { setMotion, useMotion } from '@/lib/prefs';

const links = [
  { href: '/', label: 'Home' },
  { href: '/check', label: 'Check a Car' },
  { href: '/#how-it-works', label: 'How It Works' },
  { href: '/configurator', label: 'VANTA R Configurator' },
];

export default function Navbar() {
  const menu = useRef<HTMLDialogElement>(null);
  const close = () => menu.current?.close();
  const motion = useMotion();

  return (
    <>
      <header className="sticky top-0 z-40 flex h-[4.25rem] items-center justify-between bg-page px-gutter print:hidden">
        <div className="flex items-center gap-6">
          <Link href="/" translate="no" className="flex min-h-11 items-center gap-2 text-xl font-semibold tracking-[-0.04em]">
            <span aria-hidden="true" className="h-3.5 w-3.5 -skew-y-[21.8deg] bg-hot" />
            ClearCar
          </Link>
          <p className="hidden text-xs font-semibold leading-tight text-muted md:block">Used car checks<br />India</p>
        </div>
        <nav aria-label="Main" className="flex items-center gap-3 text-sm font-semibold min-[360px]:gap-5 sm:gap-7">
          <button type="button" aria-label={motion ? 'Pause motion' : 'Play motion'} onClick={() => setMotion(!motion)} className="flex min-h-11 min-w-6 items-center justify-center gap-2 hover:text-hot">
            {motion ? <Pause size={16} aria-hidden="true" /> : <Play size={16} aria-hidden="true" />}
            <span aria-hidden="true" className="hidden sm:inline">{motion ? 'Pause Motion' : 'Play Motion'}</span>
          </button>
          <Link href="/check" className="flex min-h-11 items-center hover:text-hot">Check a Car</Link>
          <button type="button" onClick={() => menu.current?.showModal()} className="min-h-11 hover:text-hot">Menu</button>
        </nav>
      </header>

      <dialog ref={menu} aria-label="Menu" className="menu bg-black text-ink">
        <div className="flex min-h-full flex-col px-gutter pb-[max(2rem,env(safe-area-inset-bottom))] pt-[max(1rem,env(safe-area-inset-top))]">
          <div className="flex h-[2.25rem] items-center justify-end">
            <button type="button" onClick={close} className="-mr-2 min-h-11 px-2 text-sm hover:underline hover:underline-offset-[0.3em]">
              Close
            </button>
          </div>
          <ul className="my-auto py-8">
            {links.map((link) => (
              <li key={link.href}>
                <Link
                  href={link.href}
                  prefetch={link.href === '/configurator' ? false : undefined}
                  onClick={close}
                  className="inline-block py-2 font-medium tracking-[-0.03em] text-[clamp(2.4rem,1.2rem+5vw,5.5rem)] leading-[1.05] tracking-[-0.03em] text-ink/60 transition-colors duration-200 hover:text-hot focus-visible:text-hot"
                >
                  {link.label}
                </Link>
              </li>
            ))}
          </ul>
          <div className="flex flex-wrap items-center justify-between gap-x-8 text-sm text-muted">
            <a href="mailto:support@clearcar.in" className="flex min-h-11 items-center hover:text-hot">support@clearcar.in</a>
            <button type="button" aria-pressed={motion} onClick={() => setMotion(!motion)} className="min-h-11 hover:text-hot">
              {motion ? 'Motion On' : 'Motion Off'}
            </button>
          </div>
        </div>
      </dialog>
    </>
  );
}

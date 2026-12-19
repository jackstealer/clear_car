'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowLeftRight } from 'lucide-react';
import PlateForm from '@/components/landing/PlateForm';
import { useMotion } from '@/lib/prefs';
import { startStage, type Car, type Stage as Running } from './renderer';

const cars: { id: Car; name: string }[] = [
  { id: 'm800', name: 'Maruti 800' },
  { id: 'thar', name: 'Mahindra Thar' },
  { id: 'wagonr', name: 'Wagon R' },
  { id: 'scorpio', name: 'Scorpio' },
];

function useStage(world: boolean) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const label = useRef<HTMLParagraphElement>(null);
  const stage = useRef<Running | null>(null);
  const first = useRef<Car>('m800'); // the car to open with, should one be picked before the stage is up

  useEffect(() => {
    const start = () => {
      stage.current = startStage(canvas.current!, {
        world,
        car: first.current,
        onLabel: (x, y) => {
          label.current!.style.transform = `translate(${x}px, ${y}px) translateY(-100%) skewY(-21.8deg)`;
          label.current!.style.visibility = 'visible';
        },
      });
    };
    // Let the page become usable first. Safari has no requestIdleCallback.
    const idle = 'requestIdleCallback' in window;
    const waiting = idle ? requestIdleCallback(start, { timeout: 1500 }) : setTimeout(start, 200);
    return () => {
      if (idle) cancelIdleCallback(waiting as number);
      else clearTimeout(waiting);
      stage.current?.destroy();
      stage.current = null;
    };
  }, [world]);

  const show = useCallback((car: Car) => {
    first.current = car;
    stage.current?.setCar(car);
  }, []);

  return { canvas, label, show };
}

/** Sits on the top edge of the frame around the car */
const tag = 'invisible absolute left-0 top-0 origin-bottom-left whitespace-nowrap bg-hot px-2 py-1 font-mono text-[0.68rem] uppercase leading-tight text-black sm:text-xs';

/** The landing screen: the road, the car, and the number field */
export default function Stage() {
  const { canvas, label, show } = useStage(true);
  const [index, setIndex] = useState(0);
  const [picked, setPicked] = useState(false);
  const motion = useMotion();
  const car = cars[index];

  useEffect(() => show(car.id), [car, show]);

  // The cars take turns until the visitor picks one
  useEffect(() => {
    if (picked || !motion) return;
    const timer = setInterval(() => !document.hidden && setIndex((i) => (i + 1) % cars.length), 6000);
    return () => clearInterval(timer);
  }, [picked, motion]);

  const next = () => {
    setPicked(true);
    setIndex((index + 1) % cars.length);
  };

  return (
    <div className="px-gutter">
      <section className="panel relative isolate h-[calc(100svh-7.5rem)] max-h-[64rem] min-h-[35rem] overflow-hidden">
        <canvas ref={canvas} aria-hidden="true" className="absolute inset-0 -z-10 h-full w-full" />
        <p ref={label} translate="no" className={tag}>{car.name}</p>

        <h1 className="iso-up iso-in absolute left-[6%] top-[21%] text-[clamp(2.7rem,1.3rem+3.5vw,5rem)] font-medium leading-[0.9] tracking-[-0.05em] lg:left-[27%] lg:top-[21%]">
          Know Before<br />You Buy.
        </h1>
        <p className="iso-down iso-in absolute bottom-[9.5rem] left-[6%] max-w-[13ch] text-[clamp(1.2rem,0.9rem+0.9vw,1.8rem)] font-medium leading-[1] tracking-[-0.04em] [--wait:180ms] sm:max-w-[16ch] lg:bottom-[max(24%,11rem)] lg:left-[25%]">
          Records, damage, price and upkeep for any used car in India.
        </p>
        <p className="iso-down iso-in absolute left-[56%] top-[70%] hidden max-w-[17ch] text-[clamp(1rem,0.7rem+0.75vw,1.45rem)] font-medium leading-[1.02] tracking-[-0.035em] [--wait:320ms] lg:block">
          One report, and the message to send the seller.
        </p>

        <div className="absolute inset-x-3 bottom-5 flex items-end justify-center gap-2.5 sm:bottom-6">
          <PlateForm bar />
          <button type="button" onClick={next} aria-label="Show another car" title="Show another car" className="absolute bottom-full right-0 mb-2.5 flex h-[3.75rem] w-[3.75rem] shrink-0 items-center justify-center rounded-full bg-black text-white sm:static sm:mb-0 transition-colors duration-200 hover:bg-hot hover:text-black">
            <ArrowLeftRight size={20} aria-hidden="true" />
          </button>
        </div>
      </section>
      <div className="flex min-h-[3.25rem] items-center justify-between gap-6 text-xs font-semibold text-muted">
        <p>Free report, no signup</p>
        <a href="#how-it-works" className="flex min-h-11 items-center hover:text-hot">How It Works</a>
      </div>
    </div>
  );
}

/** A car on the grid under scan, tagged with the number being checked */
export function Scan({ number, className = '' }: { number: string; className?: string }) {
  const { canvas, label } = useStage(false);
  return (
    <div aria-hidden="true" className={`panel relative isolate overflow-hidden print:hidden ${className}`}>
      <canvas ref={canvas} className="absolute inset-0 -z-10 h-full w-full" />
      <p ref={label} translate="no" className={tag}>{number || 'Your car'}</p>
    </div>
  );
}

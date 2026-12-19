import Image from 'next/image';
import Link from 'next/link';
import Stage from '@/components/stage/Stage';
import PlateForm from '@/components/landing/PlateForm';

const checks = [
  {
    title: 'Who owned it, and who still has a claim on it',
    text: 'Owners, loan, challans, insurance and blacklist status, from registration records.',
    still: { src: '/stills/wagonr-rear.webp', alt: 'Rear of a blue Wagon R with the plate MH 02 AB 1234', width: 1440, height: 810 },
    place: 'lg:col-span-7',
  },
  {
    title: 'What the photos show',
    text: 'Add up to six. The scan looks for dents, scratches, rust and broken parts, with a repair range for each.',
    still: { src: '/stills/maruti-800.webp', alt: 'Front corner of a red Maruti 800', width: 900, height: 1125 },
    place: 'lg:col-span-5',
  },
  {
    title: 'What it will cost to keep',
    text: 'Expected service, parts and repairs for the next three years, year by year.',
    still: { src: '/stills/thar-wheel.webp', alt: 'Rear wheel of a red Thar', width: 1000, height: 1000 },
    place: 'lg:col-span-5',
  },
  {
    title: 'What it is worth',
    text: 'A fair price set against the asking price, so you know if it is too high and by how much.',
    still: { src: '/stills/thar-profile.webp', alt: 'Side view of a red Thar against an ochre wall', width: 1600, height: 800 },
    place: 'lg:col-span-7',
  },
  {
    title: 'What to say to the seller',
    text: 'A trust score, and a message built on what the report found, ready to send on WhatsApp.',
    still: { src: '/stills/scorpio.webp', alt: 'White Scorpio on a dark green background', width: 1440, height: 810 },
    place: 'lg:col-span-12',
  },
];

const steps = [
  { title: 'Enter the number', text: 'Type the registration number. Add the asking price and photos if you have them.' },
  { title: 'We check the car', text: 'Ownership, loan, challans and blacklist status, a fair price, and three years of upkeep.' },
  { title: 'Negotiate', text: 'Get a trust score, a list of what to settle before you pay, and a ready message for the seller.' },
];

const sample = [
  ['History', '26 / 30'],
  ['Condition', '18 / 25'],
  ['Price', '21 / 25'],
  ['Reliability', '13 / 20'],
];

const local = [
  { title: 'Car from another state', text: 'Pick where you live. The report adds the NOC, road tax and new number you will need.' },
  { title: 'Old cars in Delhi NCR', text: 'Get a warning when a diesel or petrol car is close to the age limit.' },
  { title: 'Papers and forms', text: 'Forms 28, 29, 30 and 35, PUC and FASTag, each where you need it.' },
  { title: 'Hindi or English', text: 'Read the advice and write to the seller in either one.' },
];

export default function Home() {
  return (
    <>
      <Stage />

      <section className="px-gutter pb-28 pt-28 lg:pt-40">
        <h2 className="iso-up iso-view max-w-[12ch] text-[clamp(2.6rem,1.5rem+4vw,5rem)] leading-[0.92] tracking-[-0.05em]">What the report checks</h2>
        <ul className="mt-20 grid gap-3 lg:mt-28 lg:grid-cols-12">
          {checks.map(({ title, text, still, place }) => (
            <li key={title} className={`copy-in panel flex flex-col overflow-hidden ${place}`}>
              <div className="still h-[clamp(15rem,34vw,31rem)] rounded-[1.25rem]">
                <Image src={still.src} alt={still.alt} width={still.width} height={still.height} sizes={place.includes('12') ? '92vw' : '(min-width: 1024px) 55vw, 92vw'} />
              </div>
              <div className="grid gap-x-10 gap-y-3 p-6 sm:p-8 xl:grid-cols-2">
                <h3 className="max-w-[20ch] text-[clamp(1.5rem,1.2rem+0.9vw,2.1rem)] leading-[1.05] tracking-[-0.035em]">{title}</h3>
                <p className="max-w-[30rem] leading-relaxed text-muted">{text}</p>
              </div>
            </li>
          ))}
        </ul>
      </section>

      <section className="px-gutter">
        <div className="panel grid-floor px-6 pb-6 pt-28 sm:px-12 sm:pb-12 lg:pt-40">
          <h2 className="iso-up iso-view max-w-[10ch] text-[clamp(2.6rem,1.5rem+4vw,5rem)] leading-[0.92] tracking-[-0.05em]">Built for buying in India</h2>
          <ul className="mt-16 grid gap-3 sm:grid-cols-2 lg:mt-24">
            {local.map((item) => (
              <li key={item.title} className="copy-in rounded-2xl bg-black p-6 sm:p-8">
                <h3 className="text-2xl leading-tight tracking-[-0.035em]">{item.title}</h3>
                <p className="mt-3 max-w-[30rem] leading-relaxed text-muted">{item.text}</p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <section id="how-it-works" className="scroll-mt-20 px-gutter pt-28 lg:pt-40">
        <div className="grid gap-x-16 gap-y-16 lg:grid-cols-[1.35fr_1fr]">
          <div>
            <h2 className="text-title">How It Works</h2>
            <ol className="mt-10">
              {steps.map((step) => (
                <li key={step.title} className="copy-in grid gap-x-8 gap-y-2 border-t border-line py-7 sm:grid-cols-[14rem_1fr]">
                  <h3 className="text-2xl leading-tight tracking-[-0.035em]">{step.title}</h3>
                  <p className="max-w-[34rem] leading-relaxed text-muted">{step.text}</p>
                </li>
              ))}
            </ol>
          </div>
          <figure className="copy-in panel self-end p-6 sm:p-8">
            <figcaption className="text-sm text-muted">Sample report, not a real car</figcaption>
            <p className="mt-2 flex items-baseline gap-5">
              <span className="text-[7rem] font-medium leading-none tracking-[-0.06em] text-hot">B+</span>
              <span className="text-lg">{`Trust score ${78} / 100`}</span>
            </p>
            <dl className="mt-6 tabular-nums">
              {sample.map(([label, score]) => (
                <div key={label} className="flex justify-between border-t border-line py-3">
                  <dt>{label}</dt>
                  <dd>{score}</dd>
                </div>
              ))}
            </dl>
          </figure>
        </div>
      </section>

      <section className="px-gutter pb-3 pt-28 lg:pt-40">
        <div className="panel grid-floor grid gap-12 px-6 pb-8 pt-32 sm:px-12 sm:pb-12 lg:grid-cols-2 lg:items-end lg:pt-48">
          <div>
            <h2 className="iso-up iso-view max-w-[12ch] text-[clamp(2.3rem,1.4rem+3.2vw,4.4rem)] leading-[0.92] tracking-[-0.05em]">Found one you like? Check it first.</h2>
            <p className="mt-10 text-muted">
              Want to play first?{' '}
              <Link href="/configurator" prefetch={false} className="text-link text-ink">Open the VANTA R configurator</Link>
            </p>
          </div>
          <div className="lg:w-[27rem] lg:justify-self-end">
            <PlateForm />
          </div>
        </div>
      </section>
    </>
  );
}

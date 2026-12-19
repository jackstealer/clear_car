import Link from 'next/link';

// Credit the licence requires: name, page, maker
const models = [
  ['Maruti 800', 'f9cf3f22dcbb49be946974df5bd94856', 'Gouravsuthar'],
  ['Wagon R', 'e6a63979813c4ee8953a740f05aa3d9e', 'Gouravsuthar'],
  ['Scorpio', '72d817ff5bb5467a9a4af5b8bcec3049', 'Gouravsuthar'],
  ['Mahindra Thar', 'f045413d71d743c58682881cb7421d64', 'NEYCER'],
  ['Auto-rickshaw', '22f4f16b3d30497b827b74c5a2931099', 'hariharan.htmfx'],
];

export default function Footer() {
  return (
    <footer className="print:hidden relative border-t border-line px-gutter py-10 text-sm">
      <div className="flex flex-col justify-between gap-8 md:flex-row md:items-end">
        <nav aria-label="Footer" className="flex flex-wrap gap-x-7 gap-y-1">
          <Link href="/check" className="text-link flex min-h-11 items-center no-underline hover:underline">Check a Car</Link>
          <Link href="/#how-it-works" className="text-link flex min-h-11 items-center no-underline hover:underline">How It Works</Link>
          <Link href="/configurator" prefetch={false} className="text-link flex min-h-11 items-center no-underline hover:underline">VANTA R Configurator</Link>
          <a href="mailto:support@clearcar.in" className="text-link flex min-h-11 items-center no-underline hover:underline">support@clearcar.in</a>
        </nav>
        <p className="max-w-[34rem] text-muted md:text-right">
          © {new Date().getFullYear()} ClearCar, Mumbai, India
          <br />
          Car pictures made from{' '}
          {models.map(([name, id, maker]) => (
            <span key={id}><a href={`https://sketchfab.com/3d-models/${id}`} className="text-link">{name}</a> ({maker}), </span>
          ))}
          <a href="https://creativecommons.org/licenses/by/4.0/" className="text-link">CC BY 4.0</a>, modified. Trees, stones and ground from <a href="https://polyhaven.com" className="text-link">Poly Haven</a>.
          <br />
          ClearCar is not linked to any car maker.
        </p>
      </div>
    </footer>
  );
}

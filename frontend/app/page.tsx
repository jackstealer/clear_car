import Hero from '@/components/landing/Hero';

export default function Home() {
  return (
    <main className="min-h-screen">
      <Hero />
      
      {/* Additional sections will be added here */}
      <div id="how-it-works" className="container mx-auto px-4 py-20">
        <div className="text-center">
          <h2 className="font-display text-4xl font-bold mb-4">
            How It Works
          </h2>
          <p className="text-clearcar-muted max-w-2xl mx-auto">
            Get complete vehicle intelligence in three simple steps
          </p>
        </div>
      </div>
    </main>
  );
}

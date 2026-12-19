export default function Message({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="flex min-h-svh flex-col items-start justify-center px-gutter py-24">
      <h1 className="max-w-[20ch] text-title">{title}</h1>
      <div className="mt-6 max-w-[34rem] space-y-8 text-lg">{children}</div>
    </div>
  );
}

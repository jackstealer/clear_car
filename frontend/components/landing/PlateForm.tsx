'use client';

import { useId, useState } from 'react';
import { useRouter } from 'next/navigation';
import PlateInput from '@/components/common/PlateInput';
import { useClearCarStore } from '@/lib/store';
import { isValidVehicleNumber } from '@/lib/utils';

/** `bar` is the single-row version that floats over the stage */
export default function PlateForm({ bar = false }: { bar?: boolean }) {
  const [input, setInput] = useState('');
  const [error, setError] = useState('');
  const router = useRouter();
  const setVehicleNumber = useClearCarStore((state) => state.setVehicleNumber);
  const id = useId();

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    if (!isValidVehicleNumber(input)) {
      setError('Enter a full registration number, for example MH02AB1234');
      document.getElementById(id)?.focus();
      return;
    }
    setVehicleNumber(input);
    router.push('/check');
  };

  const field = (
    <PlateInput
      id={id}
      name="vehicle-number"
      value={input}
      onValueChange={(value) => {
        setInput(value);
        setError('');
      }}
      aria-invalid={Boolean(error)}
      aria-describedby={error || !bar ? `${id}-note` : undefined}
      small={bar}
    />
  );

  if (bar) {
    return (
      <form onSubmit={handleSubmit} noValidate className="relative min-w-0 max-w-[29rem] flex-1">
        {error && (
          <p id={`${id}-note`} role="alert" className="absolute bottom-full left-0 right-[4.5rem] mb-2.5 rounded-2xl sm:right-auto bg-black px-5 py-3 text-sm font-medium text-danger">
            {error}
          </p>
        )}
        <label htmlFor={id} className="sr-only">Registration number</label>
        <div className="flex h-[3.75rem] items-center gap-1.5 rounded-full bg-black p-1.5">
          {field}
          <button type="submit" className="button h-full min-h-0 shrink-0 px-5 sm:px-7"><span>Check<span className="hidden sm:inline"> This Car</span></span></button>
        </div>
      </form>
    );
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="max-w-[27rem]">
      <label htmlFor={id} className="mb-3 block text-sm font-medium">Registration number</label>
      {field}
      <div className="mt-4 flex items-center gap-5">
        <button type="submit" className="button shrink-0">Check This Car</button>
        <p id={`${id}-note`} role={error ? 'alert' : undefined} className={`text-sm leading-snug ${error ? 'font-medium text-danger' : 'text-muted'}`}>
          {error || 'Free report, no signup'}
        </p>
      </div>
    </form>
  );
}

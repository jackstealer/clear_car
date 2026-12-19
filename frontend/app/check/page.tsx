'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useClearCarStore } from '@/lib/store';
import { createReport, uploadPhotos } from '@/lib/api';
import LoadingSpinner from '@/components/common/LoadingSpinner';
import PlateInput from '@/components/common/PlateInput';
import { Scan } from '@/components/stage/Stage';
import RecentReports from '@/components/report/RecentReports';
import { formatINR, formatLakh, isValidVehicleNumber } from '@/lib/utils';
import { isBharatSeries, stateOf } from '@/lib/india';
import { X } from 'lucide-react';
import { useDropzone } from 'react-dropzone';

const MAX_PHOTOS = 6;
const MIN_PRICE = 10_000; // Same limit as ReportCreate in backend/schemas/report.py

export default function CheckPage() {
  const router = useRouter();
  const { vehicleNumber, setVehicleNumber } = useClearCarStore();
  const state = stateOf(vehicleNumber);

  const [askingPrice, setAskingPrice] = useState('');
  const [photos, setPhotos] = useState<{ file: File; preview: string }[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    onDrop: (accepted, rejected) => {
      const room = MAX_PHOTOS - photos.length;
      setError(
        rejected.length > 0 ? 'Photos must be JPEG or PNG, up to 10 MB each.'
          : accepted.length > room ? `Only ${MAX_PHOTOS} photos can be added.`
            : ''
      );
      setPhotos([
        ...photos,
        ...accepted.slice(0, room).map((file) => ({ file, preview: URL.createObjectURL(file) })),
      ]);
    },
  });

  const removePhoto = (index: number) => {
    URL.revokeObjectURL(photos[index].preview);
    setPhotos(photos.filter((_, i) => i !== index));
  };

  const isValidNumber = isValidVehicleNumber(vehicleNumber);
  const isValidPrice = askingPrice === '' || Number(askingPrice) >= MIN_PRICE;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setIsSubmitting(true);

    try {
      const photoUrls = photos.length > 0
        ? (await uploadPhotos(photos.map((photo) => photo.file))).photo_urls
        : undefined;

      const result = await createReport({
        vehicle_number: vehicleNumber,
        asking_price: askingPrice ? Number(askingPrice) : undefined,
        photo_urls: photoUrls,
      });

      router.push(`/report/${result.report_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create report');
      setIsSubmitting(false);
    }
  };

  return (
    <div className="grid gap-x-16 px-gutter pb-24 lg:grid-cols-[minmax(0,36rem)_1fr]">
      <Scan number={vehicleNumber} className="mb-10 h-[17rem] lg:sticky lg:top-[4.25rem] lg:order-last lg:mb-0 lg:h-[calc(100svh-6rem)]" />
      <div className="lg:pt-10">
      <form onSubmit={handleSubmit} className="relative max-w-[36rem]">
        <h1 className="text-title">Check a car</h1>

        <div className="mt-10">
          <label htmlFor="vehicle-number" className="mb-3 block font-medium">Registration number</label>
          <PlateInput
            id="vehicle-number"
            name="vehicle-number"
            value={vehicleNumber}
            onValueChange={setVehicleNumber}
            aria-describedby="vehicle-number-note"
          />
          <p id="vehicle-number-note" className={`mt-3 min-h-5 text-sm ${isValidNumber ? 'text-success' : 'text-muted'}`}>
            {!isValidNumber ? 'State, district, series and four digits, for example MH02AB1234. BH numbers work too.'
              : isBharatSeries(vehicleNumber) ? 'Bharat series registration'
                : state ? `${state} registration`
                  : 'Looks right'}
          </p>
        </div>

        <div className="mt-8">
          <label htmlFor="asking-price" className="mb-3 block font-medium">
            Asking price in ₹ <span className="font-normal text-muted">(optional)</span>
          </label>
          <input
            id="asking-price"
            name="asking-price"
            type="text"
            inputMode="numeric"
            autoComplete="off"
            value={askingPrice}
            onChange={(e) => setAskingPrice(e.target.value.replace(/\D/g, '').slice(0, 9))}
            placeholder="550000"
            aria-describedby="asking-price-note"
            className="w-full rounded-xl border border-ink/40 bg-transparent px-4 py-4 text-2xl tabular-nums placeholder:text-[#8f8f88] focus-visible:outline-offset-8"
          />
          <p id="asking-price-note" className={`mt-3 min-h-5 text-sm ${isValidPrice ? 'text-muted' : 'font-medium text-danger'}`}>
            {!isValidPrice ? 'Enter the full amount, at least ₹10,000'
              : askingPrice ? `${formatINR(Number(askingPrice))}${Number(askingPrice) >= 100_000 ? ` (${formatLakh(Number(askingPrice))})` : ''}`
                : 'Tells you whether the car is overpriced'}
          </p>
        </div>

        <fieldset className="mt-8">
          <legend className="mb-3 font-medium">
            Photos <span className="font-normal text-muted">(optional)</span>
          </legend>
          <div
            {...getRootProps()}
            className={`cursor-pointer rounded-xl border border-dashed border-ink/50 px-6 py-9 transition-colors duration-200 hover:border-hot ${isDragActive ? 'bg-hot/20' : 'bg-panel'}`}
          >
            <input {...getInputProps()} aria-label="Car photos" />
            <p className="font-medium">{isDragActive ? 'Drop to add' : 'Drop photos here, or choose files'}</p>
            <p className="mt-1 text-sm tabular-nums text-muted">
              {`JPEG or PNG, up to 10 MB each. ${photos.length} of ${MAX_PHOTOS} added.`}
            </p>
          </div>

          {photos.length > 0 && (
            <ul className="mt-4 grid grid-cols-3 gap-3">
              {photos.map((photo, index) => (
                <li key={photo.preview} className="relative">
                  {/* eslint-disable-next-line @next/next/no-img-element -- local blob preview */}
                  <img src={photo.preview} alt={`Photo ${index + 1}`} width={180} height={128} className="h-32 w-full object-cover" />
                  <button
                    type="button"
                    aria-label={`Remove photo ${index + 1}`}
                    onClick={() => removePhoto(index)}
                    className="absolute right-0 top-0 flex h-11 w-11 items-center justify-center bg-black text-white hover:bg-hot hover:text-black"
                  >
                    <X size={18} aria-hidden="true" />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </fieldset>

        {error && <p role="alert" className="mt-6 border border-danger bg-panel/50 p-4 text-danger">{error}</p>}

        <button type="submit" disabled={!isValidNumber || !isValidPrice || isSubmitting} aria-busy={isSubmitting} className="button mt-9 w-full sm:w-auto sm:min-w-[15rem]">
          {isSubmitting ? <><LoadingSpinner size="sm" /> Creating Report…</> : 'Create Report'}
        </button>
      </form>
      <RecentReports />
      </div>
    </div>
  );
}

'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useClearCarStore } from '@/lib/store';
import { createReport, uploadPhotos } from '@/lib/api';
import HudLabel from '@/components/common/HudLabel';
import GlassCard from '@/components/common/GlassCard';
import LoadingSpinner from '@/components/common/LoadingSpinner';
import { formatVehicleNumber, isValidVehicleNumber, detectPlatform } from '@/lib/utils';
import { Upload, X } from 'lucide-react';
import { useDropzone } from 'react-dropzone';

export default function CheckPage() {
  const router = useRouter();
  const { vehicleNumber, setVehicleNumber, inputMode, setInputMode, uploadedPhotos, addPhoto, removePhoto } = useClearCarStore();
  
  const [localVehicleNumber, setLocalVehicleNumber] = useState(vehicleNumber);
  const [listingUrl, setListingUrl] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  const { getRootProps, getInputProps } = useDropzone({
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    maxFiles: 6,
    onDrop: (acceptedFiles) => {
      acceptedFiles.forEach((file) => {
        if (uploadedPhotos.length < 6) {
          addPhoto(file);
        }
      });
    },
  });

  const handleSubmit = async () => {
    setError('');
    setIsSubmitting(true);

    try {
      let photoUrls: string[] = [];

      // Upload photos if any
      if (uploadedPhotos.length > 0) {
        const uploadResult = await uploadPhotos(uploadedPhotos);
        photoUrls = uploadResult.photo_urls;
      }

      // Create report
      const result = await createReport({
        vehicle_number: localVehicleNumber.replace(/\s/g, ''),
        listing_url: inputMode === 'url' ? listingUrl : undefined,
        photo_urls: photoUrls.length > 0 ? photoUrls : undefined,
      });

      // Navigate to report page
      router.push(`/report/${result.report_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create report');
      setIsSubmitting(false);
    }
  };

  const isValid = inputMode === 'vehicle' 
    ? isValidVehicleNumber(localVehicleNumber.replace(/\s/g, ''))
    : listingUrl.startsWith('http');

  return (
    <div className="min-h-screen pt-24 pb-12">
      <div className="container mx-auto px-4 max-w-4xl">
        <HudLabel section="INPUT_CONSOLE" />

        <GlassCard withBrackets className="mb-8">
          {/* Toggle */}
          <div className="flex gap-4 mb-6">
            <button
              onClick={() => setInputMode('vehicle')}
              className={`flex-1 py-3 px-6 rounded-lg font-mono text-sm uppercase tracking-wider transition-all ${
                inputMode === 'vehicle'
                  ? 'bg-clearcar-blue text-white'
                  : 'bg-clearcar-card text-clearcar-muted hover:text-white'
              }`}
            >
              Vehicle Number
            </button>
            <button
              onClick={() => setInputMode('url')}
              className={`flex-1 py-3 px-6 rounded-lg font-mono text-sm uppercase tracking-wider transition-all ${
                inputMode === 'url'
                  ? 'bg-clearcar-blue text-white'
                  : 'bg-clearcar-card text-clearcar-muted hover:text-white'
              }`}
            >
              Listing URL
            </button>
          </div>

          {/* Input */}
          {inputMode === 'vehicle' ? (
            <div className="space-y-2">
              <input
                type="text"
                value={localVehicleNumber}
                onChange={(e) => {
                  const formatted = formatVehicleNumber(e.target.value);
                  setLocalVehicleNumber(formatted);
                  setVehicleNumber(formatted.replace(/\s/g, ''));
                }}
                placeholder="MH 02 AB 1234"
                className="w-full px-6 py-4 bg-clearcar-card border border-clearcar-border rounded-lg text-white placeholder:text-clearcar-muted glow-input font-mono text-lg"
              />
              {localVehicleNumber && (
                <p className={`text-sm ${isValidVehicleNumber(localVehicleNumber.replace(/\s/g, '')) ? 'text-clearcar-success' : 'text-clearcar-danger'}`}>
                  {isValidVehicleNumber(localVehicleNumber.replace(/\s/g, '')) ? '✓ Valid format' : '✗ Invalid format'}
                </p>
              )}
            </div>
          ) : (
            <div className="space-y-2">
              <input
                type="url"
                value={listingUrl}
                onChange={(e) => setListingUrl(e.target.value)}
                placeholder="https://www.cars24.com/..."
                className="w-full px-6 py-4 bg-clearcar-card border border-clearcar-border rounded-lg text-white placeholder:text-clearcar-muted glow-input"
              />
              {listingUrl && detectPlatform(listingUrl) && (
                <p className="text-sm text-clearcar-success">
                  ✓ {detectPlatform(listingUrl)} detected
                </p>
              )}
            </div>
          )}
        </GlassCard>

        {/* Photo Upload */}
        <GlassCard withBrackets className="mb-8">
          <h3 className="font-display text-xl font-bold mb-4">
            Upload Photos (Optional)
          </h3>
          <p className="text-sm text-clearcar-muted mb-6">
            Add up to 6 photos for AI damage detection
          </p>

          <div
            {...getRootProps()}
            className="border-2 border-dashed border-clearcar-border rounded-lg p-8 text-center cursor-pointer hover:border-clearcar-blue transition-colors"
          >
            <input {...getInputProps()} />
            <Upload className="w-12 h-12 mx-auto mb-4 text-clearcar-muted" />
            <p className="text-clearcar-muted">
              Drag & drop photos here, or click to select
            </p>
            <p className="text-xs text-clearcar-muted mt-2">
              {uploadedPhotos.length}/6 photos added
            </p>
          </div>

          {/* Photo previews */}
          {uploadedPhotos.length > 0 && (
            <div className="grid grid-cols-3 gap-4 mt-6">
              {uploadedPhotos.map((photo, index) => (
                <div key={index} className="relative group">
                  <img
                    src={URL.createObjectURL(photo)}
                    alt={`Photo ${index + 1}`}
                    className="w-full h-32 object-cover rounded-lg"
                  />
                  <button
                    onClick={() => removePhoto(index)}
                    className="absolute top-2 right-2 p-1 bg-clearcar-danger rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    <X size={16} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </GlassCard>

        {/* Error */}
        {error && (
          <div className="mb-6 p-4 bg-clearcar-danger/10 border border-clearcar-danger rounded-lg text-clearcar-danger">
            {error}
          </div>
        )}

        {/* Submit */}
        <button
          onClick={handleSubmit}
          disabled={!isValid || isSubmitting}
          className="w-full py-4 bg-clearcar-blue text-white rounded-lg font-mono text-sm uppercase tracking-wider hover:shadow-[0_0_30px_rgba(0,102,255,0.4)] transition-all disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isSubmitting ? (
            <div className="flex items-center justify-center gap-3">
              <LoadingSpinner size="sm" />
              <span>Generating Report...</span>
            </div>
          ) : (
            'Generate Report →'
          )}
        </button>
      </div>
    </div>
  );
}

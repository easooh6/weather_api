'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Notice from '../../src/components/Notice';
import { fetchWeather } from '../../src/lib/apiClient';
import { useWeatherStore } from '../../src/store/weatherStore';

function getTempColor(temp) {
  if (temp >= 30) return '#ffb199';
  if (temp >= 20) return '#ffd8a8';
  if (temp >= 10) return '#fff2b3';
  if (temp >= 0) return '#d9f2ff';
  return '#bcdcff';
}

export default function ResultPage() {
  const router = useRouter();
  const result = useWeatherStore((s) => s.result);
  const mode = useWeatherStore((s) => s.mode);
  const params = useWeatherStore((s) => s.params);
  const setResult = useWeatherStore((s) => s.setResult);
  const setNotice = useWeatherStore((s) => s.setNotice);

  useEffect(() => {
    if (!result) {
      router.replace('/');
      return;
    }

    const interval = setInterval(async () => {
      const requestParams =
        mode === 'coords'
          ? { lon: params.lon, lat: params.lat }
          : { city: params.city, country: params.country };

      try {
        const fresh = await fetchWeather(requestParams);
        setResult(fresh);
        setNotice({ type: 'success', message: 'Data updated' });
      } catch (error) {
        setNotice({
          type: 'error',
          message: error.message || 'Auto refresh failed'
        });
      }
    }, 60000);

    return () => clearInterval(interval);
  }, [mode, params, result, router, setNotice, setResult]);

  if (!result) return null;

  return (
    <main className="page" style={{ background: getTempColor(result.temperature) }}>
      <div className="card">
        <h2>Weather Result</h2>
        <Notice />
        <ul className="result-list">
          <li>
            <strong>ID:</strong> {result.id ?? '-'}
          </li>
          <li>
            <strong>City:</strong> {result.city}
          </li>
          <li>
            <strong>Country:</strong> {result.country}
          </li>
          <li>
            <strong>Temperature:</strong> {result.temperature} C
          </li>
          <li>
            <strong>Humidity:</strong> {result.humidity}
          </li>
          <li>
            <strong>Pressure:</strong> {result.pressure}
          </li>
          <li>
            <strong>Longitude:</strong> {result.longitude}
          </li>
          <li>
            <strong>Latitude:</strong> {result.latitude}
          </li>
        </ul>

        <div className="row">
          <button className="secondary" onClick={() => router.push('/')}>
            Back
          </button>
        </div>
      </div>
    </main>
  );
}

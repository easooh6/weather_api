'use client';

import { useRouter } from 'next/navigation';
import Notice from '../src/components/Notice';
import { fetchWeather } from '../src/lib/apiClient';
import { useWeatherStore } from '../src/store/weatherStore';

function validateParams(mode, params) {
  if (mode === 'coords') {
    const lon = Number(params.lon);
    const lat = Number(params.lat);

    if (Number.isNaN(lon) || Number.isNaN(lat)) {
      return 'Longitude and latitude must be numbers';
    }
    if (lon < -180 || lon > 180) {
      return 'Longitude must be in range [-180, 180]';
    }
    if (lat < -90 || lat > 90) {
      return 'Latitude must be in range [-90, 90]';
    }
    return null;
  }

  const country = (params.country || '').trim();
  const city = (params.city || '').trim();

  if (!country || !city) {
    return 'City and country are required';
  }
  if (!/^[A-Za-z]{2}$/.test(country)) {
    return 'Country code must have 2 latin letters, e.g. DE';
  }
  if (city.length < 2) {
    return 'City name is too short';
  }

  return null;
}

export default function HomePage() {
  const router = useRouter();
  const mode = useWeatherStore((s) => s.mode);
  const params = useWeatherStore((s) => s.params);
  const loading = useWeatherStore((s) => s.loading);

  const setMode = useWeatherStore((s) => s.setMode);
  const setParams = useWeatherStore((s) => s.setParams);
  const setLoading = useWeatherStore((s) => s.setLoading);
  const setResult = useWeatherStore((s) => s.setResult);
  const setNotice = useWeatherStore((s) => s.setNotice);

  async function onSubmit(e) {
    e.preventDefault();

    const validationError = validateParams(mode, params);
    if (validationError) {
      setNotice({ type: 'error', message: validationError });
      return;
    }

    const requestParams =
      mode === 'coords'
        ? { lon: params.lon, lat: params.lat }
        : {
            city: params.city.trim(),
            country: params.country.trim().toUpperCase()
          };

    try {
      setLoading(true);
      const data = await fetchWeather(requestParams);
      setResult(data);
      setNotice({ type: 'success', message: 'Weather loaded successfully' });
      router.push('/result');
    } catch (error) {
      setNotice({ type: 'error', message: error.message || 'Request failed' });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <div className="card">
        <h2>Weather Request</h2>
        <p className="muted">Choose coordinates or city/country.</p>
        <Notice />

        <form onSubmit={onSubmit}>
          <div className="field">
            <label>Search mode</label>
            <select value={mode} onChange={(e) => setMode(e.target.value)}>
              <option value="coords">Longitude / Latitude</option>
              <option value="city">Country / City</option>
            </select>
          </div>

          {mode === 'coords' ? (
            <>
              <div className="field">
                <label>Longitude</label>
                <input
                  type="number"
                  step="any"
                  value={params.lon}
                  onChange={(e) => setParams({ lon: e.target.value })}
                  required
                />
              </div>
              <div className="field">
                <label>Latitude</label>
                <input
                  type="number"
                  step="any"
                  value={params.lat}
                  onChange={(e) => setParams({ lat: e.target.value })}
                  required
                />
              </div>
            </>
          ) : (
            <>
              <div className="field">
                <label>Country code</label>
                <input
                  value={params.country}
                  onChange={(e) => setParams({ country: e.target.value })}
                  placeholder="DE"
                  required
                />
              </div>
              <div className="field">
                <label>City</label>
                <input
                  value={params.city}
                  onChange={(e) => setParams({ city: e.target.value })}
                  placeholder="Berlin"
                  required
                />
              </div>
            </>
          )}

          <button type="submit" disabled={loading}>
            {loading ? 'Loading...' : 'Get weather'}
          </button>
        </form>
      </div>
    </main>
  );
}

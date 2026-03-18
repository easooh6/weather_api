'use client';

import { useWeatherStore } from '../store/weatherStore';

export default function Notice() {
  const notice = useWeatherStore((s) => s.notice);
  const clearNotice = useWeatherStore((s) => s.clearNotice);

  if (!notice) {
    return null;
  }

  return (
    <div className={`notice ${notice.type}`} onClick={clearNotice}>
      {notice.message}
    </div>
  );
}

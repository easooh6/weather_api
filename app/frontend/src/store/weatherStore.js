'use client';

import { create } from 'zustand';

export const useWeatherStore = create((set) => ({
  mode: 'coords',
  params: {
    lon: '',
    lat: '',
    city: '',
    country: ''
  },
  result: null,
  loading: false,
  notice: null,
  setMode: (mode) => set({ mode }),
  setParams: (patch) =>
    set((state) => ({ params: { ...state.params, ...patch } })),
  setLoading: (loading) => set({ loading }),
  setResult: (result) => set({ result }),
  setNotice: (notice) => set({ notice }),
  clearNotice: () => set({ notice: null })
}));

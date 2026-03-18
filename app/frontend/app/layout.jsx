import './globals.css';

export const metadata = {
  title: 'Weather Web',
  description: 'Simple weather frontend'
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

import './globals.css';
import type { Metadata } from 'next';
export const metadata: Metadata = { title: 'Flota Mentor AI', description: 'Asistente técnico educativo para transporte de carga en Ecuador' };
export default function Layout({children}: {children: React.ReactNode}) {return <html lang="es"><body>{children}</body></html>}

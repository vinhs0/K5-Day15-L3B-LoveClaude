import { useId } from 'react'

// Bộ icon tự vẽ (viewBox 24) — không kéo thư viện icon. Mỗi icon: mảng path nét, hoặc { fill: [...] } cho icon đặc.
const ICONS = {
  chevronDown: ['M6 9l6 6 6-6'],
  chevronUp: ['M6 15l6-6 6 6'],
  chevronRight: ['M9 6l6 6-6 6'],
  chevronLeft: ['M15 6l-6 6 6 6'],
  arrowUp: ['M12 19V5', 'M6 11l6-6 6 6'],
  arrowDown: ['M12 5v14', 'M6 13l6 6 6-6'],
  arrowRight: ['M5 12h14', 'M13 6l6 6-6 6'],
  lock: ['M7 10.5V8a5 5 0 0110 0v2.5', 'M5.5 10.5h13v9.5h-13z'],
  logout: ['M14 4.5h5v15h-5', 'M10 8l-4 4 4 4', 'M6 12h10'],
  chat: ['M4.5 5h15v10.5h-8.5L6.5 19v-3.5h-2z', 'M8.5 9.5h7', 'M8.5 12.5h4.5'],
  send: ['M4 12l16-7.5-6 15.5-2.5-6.5z', 'M11.5 13.5L20 4.5'],
  x: ['M6 6l12 12', 'M18 6L6 18'],
  check: ['M5 12.5l4.5 4.5L19 7.5'],
  checkCircle: ['M12 21a9 9 0 100-18 9 9 0 000 18z', 'M8 12.3l2.7 2.7L16 9.6'],
  copy: ['M9 9h11v11H9z', 'M15 9V4H4v11h5'],
  present: ['M3 4.5h18v12H3z', 'M12 16.5V20', 'M8 20h8'],
  trash: ['M4.5 6.5h15', 'M9.5 6.5V4h5v2.5', 'M6.5 6.5l1 13.5h9l1-13.5'],
  info: ['M12 21a9 9 0 100-18 9 9 0 000 18z', 'M12 11v5.5', 'M12 7.6h.01'],
  alert: ['M12 3.5l9.5 16.5h-19z', 'M12 10v4', 'M12 17h.01'],
  minus: ['M6 12h12'],
  plus: ['M12 6v12', 'M6 12h12'],
  pencil: ['M15.5 4.5l4 4L9 19H5v-4z'],
  clock: ['M12 21a9 9 0 100-18 9 9 0 000 18z', 'M12 7.5V12l3 2'],
  shield: ['M12 3l7.5 3v5.5c0 4.5-3.2 7.8-7.5 9.5-4.3-1.7-7.5-5-7.5-9.5V6z', 'M8.8 12.2l2.2 2.2 4.2-4.4'],
  calendar: ['M4 6.5h16V20H4z', 'M4 10.5h16', 'M8.5 4v4', 'M15.5 4v4', 'M8 14h.01', 'M12 14h.01', 'M16 14h.01'],
  users: ['M9 11a3.5 3.5 0 100-7 3.5 3.5 0 000 7z', 'M2.5 20a6.5 6.5 0 0113 0', 'M16 4.3a3.5 3.5 0 010 6.4', 'M18 14.2a6.5 6.5 0 013.5 5.8'],
  refresh: ['M20 11a8 8 0 00-14.5-4.5L4 8', 'M4 4v4h4', 'M4 13a8 8 0 0014.5 4.5L20 16', 'M20 20v-4h-4'],
  search: ['M11 18a7 7 0 100-14 7 7 0 000 14z', 'M20 20l-4-4'],
  database: ['M12 8c4.4 0 8-1.3 8-3s-3.6-3-8-3-8 1.3-8 3 3.6 3 8 3z', 'M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5', 'M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3'],
  play: ['M7 4.5v15l12-7.5z'],
  user: ['M12 12a4 4 0 100-8 4 4 0 000 8z', 'M4.5 20.5a7.5 7.5 0 0115 0'],
  inbox: ['M4 4.5h16v15H4z', 'M8.5 11.5l2.5 2.5 4.5-4.5'],
  chart: ['M5 20V12', 'M12 20V5', 'M19 20v-9'],
  settings: [
    'M12 15a3 3 0 100-6 3 3 0 000 6z',
    'M19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z',
  ],
  cap: ['M2.5 9L12 4.5 21.5 9 12 13.5z', 'M6.5 11v4.5c1.5 1.5 3.4 2.2 5.5 2.2s4-.7 5.5-2.2V11', 'M21.5 9v5'],
  menu: ['M4 7h16', 'M4 12h16', 'M4 17h16'],
  undo: ['M8 5L4 9l4 4', 'M4 9h10a6 6 0 010 12h-3'],
  pause: ['M8.5 5v14', 'M15.5 5v14'],
  timer: ['M12 21a8 8 0 100-16 8 8 0 000 16z', 'M12 9v4l2.5 1.5', 'M9.5 2.5h5'],
  download: ['M12 4v11', 'M7 10.5l5 5 5-5', 'M5 20h14'],
  // icon đặc
  bars: { fill: ['M4 13h4v8H4z', 'M10 8h4v13h-4z', 'M16 3h4v18h-4z'] },
  bolt: { fill: ['M13.5 2L4.5 13.5H11L9.5 22l10-12.5H13z'] },
  barsUp: { fill: ['M5 14h3.2v6H5z', 'M10.4 9.5h3.2V20h-3.2z', 'M15.8 5h3.2v15h-3.2z'] },
}

export default function Icon({ name, size = 18, className = '', strokeWidth = 1.9, title }) {
  const def = ICONS[name]
  const filled = def && !Array.isArray(def)
  const paths = filled ? def.fill : def || []
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill={filled ? 'currentColor' : 'none'}
      stroke={filled ? 'none' : 'currentColor'}
      strokeWidth={strokeWidth}
      strokeLinecap="round"
      strokeLinejoin="round"
      className={'shrink-0 ' + className}
      aria-hidden={title ? undefined : true}
      role={title ? 'img' : undefined}
    >
      {title && <title>{title}</title>}
      {paths.map((d, i) => (
        <path key={i} d={d} />
      ))}
    </svg>
  )
}

/** Logo chữ P của PreBrief. */
export function LogoMark({ size = 36 }) {
  const id = useId()
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden className="shrink-0">
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#c21d4d" />
          <stop offset="1" stopColor="#7d0f30" />
        </linearGradient>
      </defs>
      <path
        fill={`url(#${CSS.escape(id)})`}
        fillRule="evenodd"
        d="M7 4h11a8 8 0 010 16h-4v6.5a1.5 1.5 0 01-1.5 1.5h-4A1.5 1.5 0 017 26.5zm7 6v4h3.5a2 2 0 000-4z"
      />
    </svg>
  )
}

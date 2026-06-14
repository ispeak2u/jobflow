/** Navy rounded-square with electric-blue "JF" — used as a page-title decoration. */
export default function JFBadge({ size = 24 }: { size?: number }) {
  const r = Math.round(size / 5.5)
  const fs = Math.round(size * 0.46)
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <rect width="24" height="24" rx={r} fill="#0f2342" />
      <text
        x="12"
        y="17"
        textAnchor="middle"
        fontFamily="system-ui,Arial,sans-serif"
        fontWeight="700"
        fontSize={fs}
        fill="#2d7dd2"
      >
        JF
      </text>
    </svg>
  )
}

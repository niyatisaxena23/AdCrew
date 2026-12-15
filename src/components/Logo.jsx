import { Megaphone } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Logo({ to = '/' }) {
  return (
    <Link to={to} className="flex items-center gap-2.5" aria-label="AdCrew home">
      <span className="grid h-9 w-9 place-items-center rounded-[11px] text-white" style={{ backgroundImage: 'linear-gradient(135deg,#6D4AFF,#2F6BFF)' }}>
        <Megaphone size={18} />
      </span>
      <span className="font-display text-xl font-extrabold">AdCrew</span>
    </Link>
  )
}

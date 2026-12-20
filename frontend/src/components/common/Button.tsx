import type { ButtonHTMLAttributes, ReactNode } from 'react'
import { LoaderCircle } from 'lucide-react'

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
  loading?: boolean
  icon?: ReactNode
}

export default function Button({
  children,
  variant = 'primary',
  loading = false,
  icon,
  disabled,
  className = '',
  ...props
}: ButtonProps) {
  const base =
    'inline-flex items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-semibold transition-all disabled:opacity-50'

  const variants = {
    primary: 'bg-[#2F4BFF] text-white hover:bg-[#2339D6]',
    secondary: 'border border-black/10 bg-white text-[#16181D] hover:bg-gray-50',
    ghost: 'text-[#5B606B] hover:bg-black/5',
    danger: 'bg-red-50 text-red-600 hover:bg-red-100',
  }

  return (
    <button
      className={`${base} ${variants[variant]} ${className}`}
      disabled={disabled || loading}
      {...props}
    >
      {loading ? <LoaderCircle size={17} className="animate-spin" /> : icon}
      {children}
    </button>
  )
}

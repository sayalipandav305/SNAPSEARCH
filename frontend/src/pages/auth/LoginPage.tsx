
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Link, useNavigate } from 'react-router-dom'
import { Camera, Eye, EyeOff, Images } from 'lucide-react'
import { useAuth } from '../../context/useAuth'
import GoogleSignInButton from '../../components/auth/GoogleSignInButton'

const loginSchema = z.object({
  email: z.email('Enter a valid email address.'),
  password: z.string().min(1, 'Password is required.'),
})

type LoginFormData = z.infer<typeof loginSchema>

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [showPassword, setShowPassword] = useState(false)
  const [serverError, setServerError] = useState('')

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
  })

  const onSubmit = async (data: LoginFormData) => {
    setServerError('')

    try {
      await login(data.email, data.password)
      navigate('/dashboard', { replace: true })
    } catch {
      setServerError('Incorrect email or password. Please try again.')
    }
  }

  return (
    <main className="min-h-screen bg-[#101216] text-white">
      <div className="grid min-h-screen lg:grid-cols-2">
        <section className="relative hidden overflow-hidden lg:block">
          <img
            src="https://images.unsplash.com/photo-1531058020387-3be344556be6?w=1600&q=85"
            alt="Memorable event photography"
            className="absolute inset-0 h-full w-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black via-black/40 to-black/10" />

          <div className="absolute left-12 top-10 flex items-center gap-3">
            <div className="rounded-xl bg-white/15 p-2 backdrop-blur">
              <Camera size={24} />
            </div>
            <span className="text-xl font-bold tracking-wide">
              SNAPSEARCH AI
            </span>
          </div>

          <div className="absolute bottom-16 left-12 right-12">
            <p className="mb-4 text-sm font-semibold uppercase tracking-[0.3em] text-violet-300">
              Your moments, found
            </p>
            <h1 className="max-w-xl text-5xl font-bold leading-tight">
              Every event has a story. Find yours.
            </h1>
            <p className="mt-5 max-w-lg text-lg text-white/75">
              Discover the photographs you're part of, without scrolling
              through thousands of event pictures.
            </p>
          </div>
        </section>

        <section className="flex items-center justify-center px-6 py-12">
          <div className="w-full max-w-md">
            <div className="mb-10 flex items-center gap-3 lg:hidden">
              <Camera className="text-violet-400" size={28} />
              <span className="text-xl font-bold">SNAPSEARCH AI</span>
            </div>

            <div className="mb-8">
              <div className="mb-4 inline-flex rounded-xl bg-violet-500/15 p-3 text-violet-300">
                <Images size={26} />
              </div>
              <h2 className="text-3xl font-bold">Welcome back</h2>
              <p className="mt-2 text-sm text-gray-400">
                Sign in to find your moments.
              </p>
            </div>

            <GoogleSignInButton />

            <div className="my-7 flex items-center gap-4">
              <div className="h-px flex-1 bg-white/10" />
              <span className="text-xs uppercase tracking-wider text-gray-500">
                or continue with email
              </span>
              <div className="h-px flex-1 bg-white/10" />
            </div>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
              <div>
                <label htmlFor="email" className="mb-2 block text-sm font-medium">
                  Email address
                </label>
                <input
                  id="email"
                  type="email"
                  autoComplete="email"
                  placeholder="you@example.com"
                  {...register('email')}
                  className="w-full rounded-xl border border-white/10 bg-[#1b1e24] px-4 py-3 outline-none transition focus:border-violet-400"
                />
                {errors.email && (
                  <p className="mt-1 text-sm text-red-400">
                    {errors.email.message}
                  </p>
                )}
              </div>

              <div>
                <label htmlFor="password" className="mb-2 block text-sm font-medium">
                  Password
                </label>
                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    autoComplete="current-password"
                    placeholder="Enter your password"
                    {...register('password')}
                    className="w-full rounded-xl border border-white/10 bg-[#1b1e24] px-4 py-3 pr-12 outline-none transition focus:border-violet-400"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((value) => !value)}
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                    className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400"
                  >
                    {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
                  </button>
                </div>
                {errors.password && (
                  <p className="mt-1 text-sm text-red-400">
                    {errors.password.message}
                  </p>
                )}
              </div>

              {serverError && (
                <p role="alert" className="rounded-lg bg-red-500/10 p-3 text-sm text-red-400">
                  {serverError}
                </p>
              )}

              <button
                type="submit"
                disabled={isSubmitting}
                className="w-full rounded-xl bg-violet-500 py-3.5 font-semibold text-white transition hover:bg-violet-600 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {isSubmitting ? 'Signing in...' : 'Sign in'}
              </button>
            </form>

            <p className="mt-8 text-center text-sm text-gray-400">
              Don't have an account?{' '}
              <Link to="/register" className="font-semibold text-violet-400 hover:text-violet-300">
                Create account
              </Link>
            </p>

            <p className="mt-12 text-center text-xs text-gray-600">
              AI-powered event photo discovery
            </p>
          </div>
        </section>
      </div>
    </main>
  )
}

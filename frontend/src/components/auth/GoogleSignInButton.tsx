
import { GoogleLogin } from '@react-oauth/google'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/useAuth'

export default function GoogleSignInButton() {
  const { googleLogin } = useAuth()
  const navigate = useNavigate()

  return (
    <div className="w-full">
      <GoogleLogin
        onSuccess={async (response) => {
          if (!response.credential) return

          try {
            await googleLogin(response.credential)
            navigate('/dashboard', { replace: true })
          } catch (error) {
            console.error('Google sign-in failed:', error)
            window.alert('Google sign-in failed. Please try again.')
          }
        }}
        onError={() => {
          window.alert('Google sign-in was unsuccessful.')
        }}
        theme="outline"
        size="large"
        shape="rectangular"
        text="continue_with"
        width="100%"
      />
    </div>
  )
}

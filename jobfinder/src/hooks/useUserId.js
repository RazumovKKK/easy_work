import { useState, useEffect } from 'react'

const KEY = 'jobfinder:user_id'

export function useUserId() {
  const [userId, setUserIdState] = useState(() => {
    if (typeof window === 'undefined') return ''
    return window.localStorage.getItem(KEY) || ''
  })

  useEffect(() => {
    if (userId) window.localStorage.setItem(KEY, userId)
  }, [userId])

  function setUserId(id) {
    setUserIdState(id)
  }

  return { userId, setUserId }
}

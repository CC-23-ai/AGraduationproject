import axios from 'axios'
import { ElMessage } from 'element-plus'

const http = axios.create({
  baseURL: '/api',
  timeout: 8000,
})

// 请求拦截：自动带上 token
http.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 响应拦截：401 跳登录页（登录页本身除外，避免死循环）
http.interceptors.response.use(
  res => res,
  err => {
    const isLoginRequest = err.config?.url?.includes('/auth/login')
    if (err.response?.status === 401 && !isLoginRequest) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// 认证
export const login = (data) => http.post('/auth/login', data)
export const signup = (data) => http.post('/auth/signup', data)
export const getMe = () => http.get('/auth/me')
export const changePassword = (data) => http.put('/auth/password', data)
export const listUsers = () => http.get('/auth/users')
export const registerUser = (data) => http.post('/auth/register', data)

// 商品
export const getProducts = () => http.get('/products/')
export const createProduct = (data) => http.post('/products/', data)
export const deleteProduct = (id) => http.delete(`/products/${id}`)
export const getTrainName = () => http.get('/products/train-name')
export const setTrainName = (name) => http.post('/products/train-name', { name })
export const getTrainedName = () => http.get('/products/trained-name')

// 会话
export const createSession = () => http.post('/sessions/')
export const getMySession = () => http.get('/sessions/my')
export const getMyOrders = () => http.get('/sessions/my/orders')
export const getSessionCart = (sessionId) => http.get(`/sessions/${sessionId}/cart`)

// 购物车
export const addCartItem = (data) => http.post('/cart/items', data)
export const removeCartItem = (itemId) => http.delete(`/cart/items/${itemId}`)

// 订单
export const createOrder = (data) => http.post('/orders/', data)
export const getOrder = (orderNo) => http.get(`/orders/${orderNo}`)

// 视觉事件
export const getEvents = (sessionId) =>
  http.get('/vision/events', { params: { session_id: sessionId } })
export const confirmEvent = (eventId, action) =>
  http.post(`/vision/events/${eventId}/confirm`, { action })

// 身份绑定（方案 B）
export const listActiveSessions = () => http.get('/sessions/active')
export const listBindings = () => http.get('/sessions/bindings')
export const bindIdentity = (sessionId, visualGlobalId) =>
  http.post(`/sessions/${sessionId}/bind`, { visual_global_id: visualGlobalId })
export const unbindIdentity = (sessionId) => http.delete(`/sessions/${sessionId}/bind`)
export const listIdentityPresence = () => http.get('/vision/identities')

// 摄像头状态
export const listCameras = () => http.get('/vision/cameras')

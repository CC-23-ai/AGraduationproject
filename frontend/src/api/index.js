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

// 响应拦截：401 跳登录页
http.interceptors.response.use(
  res => res,
  err => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    } else {
      ElMessage.error(err.response?.data?.error || '请求失败')
    }
    return Promise.reject(err)
  }
)

// 认证
export const login = (data) => http.post('/auth/login', data)
export const getMe = () => http.get('/auth/me')
export const listUsers = () => http.get('/auth/users')
export const registerUser = (data) => http.post('/auth/register', data)

// 商品
export const getProducts = () => http.get('/products/')
export const createProduct = (data) => http.post('/products/', data)

// 会话
export const createSession = () => http.post('/sessions/')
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

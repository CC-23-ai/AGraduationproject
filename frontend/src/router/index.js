import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Signup from '../views/Signup.vue'
import Dashboard from '../views/Dashboard.vue'
import Products from '../views/Products.vue'
import Cart from '../views/Cart.vue'
import Orders from '../views/Orders.vue'
import Events from '../views/Events.vue'
import Users from '../views/Users.vue'
import UserHome from '../views/UserHome.vue'
import UserCart from '../views/UserCart.vue'
import UserEvents from '../views/UserEvents.vue'
import UserOrders from '../views/UserOrders.vue'
import ChangePassword from '../views/ChangePassword.vue'
import BindIdentity from '../views/BindIdentity.vue'
import Cameras from '../views/Cameras.vue'

const routes = [
  { path: '/login', name: 'login', component: Login, meta: { public: true } },
  { path: '/signup', name: 'signup', component: Signup, meta: { public: true } },

  // ---- 用户端 ----
  { path: '/my', name: 'userHome', component: UserHome, meta: { role: 'user' } },
  { path: '/my/cart', name: 'userCart', component: UserCart, meta: { role: 'user' } },
  { path: '/my/events', name: 'userEvents', component: UserEvents, meta: { role: 'user' } },
  { path: '/my/orders', name: 'userOrders', component: UserOrders, meta: { role: 'user' } },
  { path: '/change-password', name: 'changePassword', component: ChangePassword },

  // ---- 管理端 ----
  { path: '/', name: 'dashboard', component: Dashboard, meta: { role: 'admin' } },
  { path: '/products', name: 'products', component: Products, meta: { role: 'admin' } },
  { path: '/events', name: 'events', component: Events, meta: { role: 'admin' } },
  { path: '/cart', name: 'cart', component: Cart, meta: { role: 'admin' } },
  { path: '/orders', name: 'orders', component: Orders, meta: { role: 'admin' } },
  { path: '/users', name: 'users', component: Users, meta: { role: 'admin' } },
  { path: '/bindings', name: 'bindings', component: BindIdentity, meta: { role: 'admin' } },
  { path: '/cameras', name: 'cameras', component: Cameras, meta: { role: 'admin' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

function currentUser() {
  try { return JSON.parse(localStorage.getItem('user') || 'null') } catch { return null }
}

router.beforeEach(to => {
  const token = localStorage.getItem('token')
  const user = currentUser()

  // 未登录只能去登录页
  if (!to.meta.public && !token) {
    return { name: 'login' }
  }

  // 已登录访问登录页 → 按角色跳首页
  if (to.name === 'login' && token && user) {
    return { name: user.role === 'admin' ? 'dashboard' : 'userHome' }
  }

  // 角色不匹配 → 跳自己的首页
  if (to.meta.role && user && to.meta.role !== user.role) {
    return { name: user.role === 'admin' ? 'dashboard' : 'userHome' }
  }
})

export default router

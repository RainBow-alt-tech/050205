import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录' }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册' }
  },
  {
    path: '/destinations',
    name: 'Destinations',
    component: () => import('@/views/Destinations.vue'),
    meta: { title: '目的地' }
  },
  {
    path: '/destinations/:id',
    name: 'DestinationDetail',
    component: () => import('@/views/DestinationDetail.vue'),
    meta: { title: '目的地详情' }
  },
  {
    path: '/strategies',
    name: 'Strategies',
    component: () => import('@/views/Strategies.vue'),
    meta: { title: '攻略列表' }
  },
  {
    path: '/strategies/:id',
    name: 'StrategyDetail',
    component: () => import('@/views/StrategyDetail.vue'),
    meta: { title: '攻略详情' }
  },
  {
    path: '/strategy/create',
    name: 'CreateStrategy',
    component: () => import('@/views/CreateStrategy.vue'),
    meta: { title: '发布攻略', requiresAuth: true }
  },
  {
    path: '/strategy/edit/:id',
    name: 'EditStrategy',
    component: () => import('@/views/CreateStrategy.vue'),
    meta: { title: '编辑攻略', requiresAuth: true }
  },
  {
    path: '/travel-tools',
    name: 'TravelTools',
    component: () => import('@/views/TravelTools.vue'),
    meta: { title: '出行工具' }
  },
  {
    path: '/user',
    name: 'UserCenter',
    component: () => import('@/views/UserCenter.vue'),
    meta: { title: '个人中心', requiresAuth: true },
    children: [
      {
        path: 'profile',
        name: 'UserProfile',
        component: () => import('@/views/user/Profile.vue'),
        meta: { title: '个人资料' }
      },
      {
        path: 'my-strategies',
        name: 'MyStrategies',
        component: () => import('@/views/user/MyStrategies.vue'),
        meta: { title: '我的攻略' }
      },
      {
        path: 'my-favorites',
        name: 'MyFavorites',
        component: () => import('@/views/user/MyFavorites.vue'),
        meta: { title: '我的收藏' }
      },
      {
        path: 'my-followers',
        name: 'MyFollowers',
        component: () => import('@/views/user/MyFollowers.vue'),
        meta: { title: '我的关注' }
      }
    ]
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/Admin.vue'),
    meta: { title: '后台管理', requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: 'dashboard',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/Dashboard.vue'),
        meta: { title: '数据统计' }
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/Users.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'strategies',
        name: 'AdminStrategies',
        component: () => import('@/views/admin/Strategies.vue'),
        meta: { title: '攻略管理' }
      },
      {
        path: 'destinations',
        name: 'AdminDestinations',
        component: () => import('@/views/admin/Destinations.vue'),
        meta: { title: '目的地管理' }
      },
      {
        path: 'comments',
        name: 'AdminComments',
        component: () => import('@/views/admin/Comments.vue'),
        meta: { title: '评论管理' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 旅游攻略平台` : '旅游攻略平台'
  
  const userStore = useUserStore()
  const isLoggedIn = userStore.isLoggedIn
  const isAdmin = userStore.user?.is_admin
  
  if (to.meta.requiresAuth && !isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.meta.requiresAdmin && !isAdmin) {
    next({ name: 'Home' })
  } else {
    next()
  }
})

export default router

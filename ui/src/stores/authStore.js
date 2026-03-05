import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useAuthStore = create(
  persist(
    (set) => ({
      user: null,
      sessionToken: null,
      isAuthenticated: false,
      roles: [],
      rememberMe: false,

      setAuth: (user, sessionToken, roles, rememberMe = false) =>
        set({
          user,
          sessionToken,
          isAuthenticated: true,
          roles,
          rememberMe,
        }),

      clearAuth: () =>
        set({
          user: null,
          sessionToken: null,
          isAuthenticated: false,
          roles: [],
          rememberMe: false,
        }),

      hasPermission: (permission) => {
        const { roles } = useAuthStore.getState();
        const permissions = {
          farmer: ['upload_image', 'view_own_results', 'submit_feedback', 'export_own_data'],
          cooperative_admin: ['view_activity_reports', 'manage_members', 'export_cooperative_data', 'view_statistics'],
          stakeholder: ['view_environmental_reports', 'view_aggregate_stats', 'view_trends'],
        };

        return roles.some((role) => permissions[role]?.includes(permission));
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        sessionToken: state.sessionToken,
        isAuthenticated: state.isAuthenticated,
        roles: state.roles,
        rememberMe: state.rememberMe,
      }),
    }
  )
);

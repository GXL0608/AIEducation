import { computed, ref, watch } from "vue";

const USER_KEY = "aiedu_toc_user_id";
const TOKEN_KEY = "aiedu_toc_session_token";

const userId = ref<string>(localStorage.getItem(USER_KEY) || "");
const token = ref<string>(localStorage.getItem(TOKEN_KEY) || "");

watch(userId, (value) => {
  if (value) localStorage.setItem(USER_KEY, value);
  else localStorage.removeItem(USER_KEY);
});

watch(token, (value) => {
  if (value) localStorage.setItem(TOKEN_KEY, value);
  else localStorage.removeItem(TOKEN_KEY);
});

export function useAuthSession() {
  const isLoggedIn = computed(() => Boolean(userId.value && token.value));
  function setSession(nextUserId: string, nextToken: string) {
    userId.value = nextUserId.trim();
    token.value = nextToken.trim();
  }
  function clearSession() {
    userId.value = "";
    token.value = "";
  }
  return {
    userId,
    token,
    isLoggedIn,
    setSession,
    clearSession,
  };
}

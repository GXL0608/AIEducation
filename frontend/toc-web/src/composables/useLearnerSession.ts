import { computed, ref, watch } from "vue";

const KEY = "aiedu_toc_learner_id";
const learnerId = ref<string>(localStorage.getItem(KEY) || "");

watch(learnerId, (value) => {
  if (value) {
    localStorage.setItem(KEY, value);
  } else {
    localStorage.removeItem(KEY);
  }
});

export function useLearnerSession() {
  const hasLearner = computed(() => Boolean(learnerId.value));
  function setLearnerId(id: string) {
    learnerId.value = id.trim();
  }
  function clearLearnerId() {
    learnerId.value = "";
  }
  return {
    learnerId,
    hasLearner,
    setLearnerId,
    clearLearnerId,
  };
}

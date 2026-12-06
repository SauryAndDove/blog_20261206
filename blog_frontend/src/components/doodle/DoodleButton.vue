<script setup>
defineProps({
  type: { type: String, default: 'button' },
  variant: { type: String, default: 'default' }, // default | teal | yellow | danger
  size: { type: String, default: 'md' }, // md | sm
  disabled: { type: Boolean, default: false },
})
</script>

<template>
  <button
    :type="type"
    :disabled="disabled"
    class="doodle-btn"
    :class="[`doodle-btn--${variant}`, `doodle-btn--${size}`]"
  >
    <slot />
  </button>
</template>

<style scoped>
.doodle-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 24px;
  font-family: var(--font-sans);
  font-weight: var(--font-weight-extrabold);
  font-size: 18px;
  line-height: 1.2;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--color-ink);
  background: var(--color-cream);
  border: 2px dashed var(--color-ink);
  border-radius: var(--radius-buttons);
  box-shadow: 4px 4px 0 var(--color-marker-red);
  cursor: pointer;
  transition: transform 150ms linear, background-color 150ms linear, color 150ms linear,
    box-shadow 150ms linear;
}

.doodle-btn--sm {
  padding: 7px 14px;
  font-size: 14px;
  letter-spacing: 0.08em;
  box-shadow: 3px 3px 0 var(--color-marker-red);
}

.doodle-btn--teal {
  box-shadow: 4px 4px 0 var(--color-marker-teal);
}

.doodle-btn--yellow {
  background: var(--color-marker-yellow);
  color: var(--color-ink);
  box-shadow: 4px 4px 0 var(--color-marker-red);
}

.doodle-btn--danger {
  color: var(--color-marker-red);
  border-color: var(--color-marker-red);
  box-shadow: 3px 3px 0 var(--color-marker-yellow);
}

.doodle-btn:hover:not(:disabled) {
  background: var(--color-ink);
  color: var(--color-cream);
  border-color: var(--color-ink);
  transform: translate(-1px, -4px) rotate(1deg);
  box-shadow: 6px 6px 0 var(--color-marker-teal);
}

.doodle-btn--danger:hover:not(:disabled) {
  background: var(--color-marker-red);
  color: var(--color-cream);
  border-color: var(--color-ink);
  box-shadow: 6px 6px 0 var(--color-marker-yellow);
}

.doodle-btn:active:not(:disabled) {
  transform: translate(3px, 3px) scale(0.98) rotate(0deg);
  box-shadow: none;
}

.doodle-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
</style>

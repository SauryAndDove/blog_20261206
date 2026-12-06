<script setup>
defineProps({
  tape: { type: String, default: 'none' }, // none | left | right | center
  pin: { type: String, default: 'none' }, // none | red | teal | yellow
  clip: { type: Boolean, default: false },
  tilt: { type: String, default: 'none' }, // none | left | right
  interactive: { type: Boolean, default: true },
  shadow: { type: String, default: 'yellow' }, // yellow | teal | red
  compact: { type: Boolean, default: false },
})
</script>

<template>
  <div
    class="note-card"
    :class="[
      `note-card--tilt-${tilt}`,
      `note-card--shadow-${shadow}`,
      { 'note-card--interactive': interactive, 'note-card--compact': compact },
    ]"
  >
    <span v-if="tape !== 'none'" class="tape-strip" :class="`tape-strip--${tape}`" aria-hidden="true"></span>

    <span v-if="pin !== 'none'" class="thumb-pin" :class="`thumb-pin--${pin}`" aria-hidden="true">
      <span class="thumb-pin-head"></span>
      <span class="thumb-pin-dot"></span>
    </span>

    <svg
      v-if="clip"
      class="paper-clip"
      viewBox="0 0 28 56"
      fill="none"
      aria-hidden="true"
    >
      <path
        d="M19 14V38C19 44.5 9 44.5 9 38V11C9 5.5 22 5.5 22 12V36"
        stroke="#2c2c2c"
        stroke-width="2.6"
        stroke-linecap="round"
      />
    </svg>

    <slot />
  </div>
</template>

<style scoped>
.note-card {
  position: relative;
  background: var(--color-cream);
  border: 3px dashed var(--color-ink);
  border-radius: var(--radius-cards);
  padding: var(--card-padding);
  box-shadow: var(--shadow-card);
  transition: transform 150ms linear, box-shadow 150ms linear;
}

.note-card--compact {
  padding: var(--spacing-24);
}

.note-card--shadow-teal {
  box-shadow: 5px 5px 0 var(--color-marker-teal);
}

.note-card--shadow-red {
  box-shadow: 5px 5px 0 var(--color-marker-red);
}

.note-card--tilt-left {
  transform: rotate(-1.5deg);
}

.note-card--tilt-right {
  transform: rotate(1.5deg);
}

.note-card--interactive:hover {
  transform: translateY(-4px) rotate(-1deg);
  box-shadow: var(--shadow-card-hover);
}

/* Tape Strip: 96x24, -4deg, 80% yellow, jagged edges */
.tape-strip {
  position: absolute;
  top: -10px;
  width: 96px;
  height: 24px;
  background: rgba(255, 217, 61, 0.8);
  pointer-events: none;
  z-index: 2;
  clip-path: polygon(
    2px 0%,
    calc(100% - 2px) 0%,
    100% 20%,
    calc(100% - 2px) 40%,
    100% 60%,
    calc(100% - 2px) 80%,
    100% 100%,
    2px 100%,
    0% 80%,
    2px 60%,
    0% 40%,
    2px 20%
  );
}

.tape-strip--left {
  left: 18px;
  transform: rotate(-4deg);
}

.tape-strip--right {
  right: 18px;
  transform: rotate(4deg);
}

.tape-strip--center {
  left: 50%;
  transform: translateX(-50%) rotate(-3deg);
}

/* Thumbtack Pin */
.thumb-pin {
  position: absolute;
  top: -12px;
  right: 22px;
  width: 24px;
  height: 24px;
  pointer-events: none;
  z-index: 2;
}

.thumb-pin-head {
  display: block;
  width: 22px;
  height: 22px;
  border: 2px dashed var(--color-ink);
  border-radius: var(--radius-doodles);
  background: var(--color-marker-red);
  box-shadow: 2px 2px 0 var(--color-ink);
}

.thumb-pin--teal .thumb-pin-head {
  background: var(--color-marker-teal);
}

.thumb-pin--yellow .thumb-pin-head {
  background: var(--color-marker-yellow);
}

.thumb-pin-dot {
  position: absolute;
  top: 6px;
  left: 6px;
  width: 6px;
  height: 6px;
  background: var(--color-cream);
  border-radius: 50%;
}

/* Paperclip */
.paper-clip {
  position: absolute;
  top: -18px;
  left: 24px;
  width: 22px;
  height: 44px;
  pointer-events: none;
  z-index: 2;
  transform: rotate(-8deg);
}
</style>

<template>
  <main class="min-h-screen flex items-center justify-center px-4 py-10 bg-linear-to-br from-blue-50 to-indigo-100">
    <div
      class="backdrop-blur-xl bg-white/80 shadow-2xl rounded-3xl w-full max-w-3xl p-6 md:p-10 border border-white/40">
      <!-- Header -->
      <header class="text-center mb-10">
        <h1
          class="font-khmer text-3xl md:text-4xl font-extrabold bg-linear-to-br from-blue-600 to-indigo-600 bg-clip-text text-transparent drop-shadow">
          ការវែកមុខអត្ថបទភាសាខ្មែរ
        </h1>
        <h2 class="font-latin text-lg md:text-xl text-gray-700 font-semibold mt-1">
          Khmer Text Classification Demo
        </h2>

        <p class="font-khmer text-gray-600 mt-4 text-sm md:text-base leading-relaxed max-w-2xl mx-auto px-4 sm:px-8">
          សូមបញ្ចូលអត្ថបទភាសាខ្មែរ ដើម្បីឱ្យម៉ូដែល Machine Learning របស់យើងធ្វើការវែកចែកប្រភេទ (label) តាមខ្លឹមសារ។
          ប្រសិនបើលទ្ធផលមានកំហុស សូមផ្តល់ព័ត៌មានត្រឹមត្រូវ និងមតិយោបល់បន្ថែម ដើម្បីជួយបន្ថែមគុណភាពទិន្នន័យ
          និងកែលម្អសមត្ថភាពម៉ូដែលនៅអនាគត។
        </p>
      </header>

      <!-- Input Section -->
      <section class="font-khmer space-y-3">
        <label for="textInput" class="block font-semibold text-gray-800">អត្ថបទ / Text</label>

        <textarea id="textInput" v-model="text" :class="[
          'w-full rounded-2xl p-4 min-h-[150px] resize-y border transition-all shadow-inner bg-white/60 backdrop-blur-md focus:ring-4',
          error ? 'border-red-500 focus:ring-red-300' : 'border-gray-300 focus:ring-blue-300'
        ]" placeholder="សូមវាយបញ្ចូលអត្ថបទរបស់អ្នកនៅទីនេះ…" maxlength="2500"></textarea>

        <div class="flex justify-between items-center text-sm">
          <span :class="error ? 'text-red-600 font-medium' : 'text-gray-500'">
            {{ error ? 'សូមបញ្ចូលអត្ថបទមុនពេលវែកមុខ / Please enter text.' : '' }}
          </span>
          <span class="text-gray-500">{{ text?.length || 0 }} / 2500</span>
        </div>

        <!-- Buttons -->
        <div class="font-khmer mt-4 flex flex-col sm:flex-row gap-4">
          <button class="w-full sm:w-auto px-6 py-3 rounded-full font-semibold text-white
            bg-linear-to-br from-blue-600 to-indigo-600 shadow-lg hover:shadow-xl
            active:scale-[0.98] transition disabled:opacity-50" @click="handleClassify"
            :disabled="loading || !text.trim()">
            <span v-if="!loading" class="flex items-center gap-2">
              <!-- SEARCH ICON -->
              <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24"
                stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                  d="M21 21l-4.35-4.35M10 18a8 8 0 100-16 8 8 0 000 16z" />
              </svg>
              វែកមុខ / Classify
            </span>

            <span v-else class="flex items-center gap-2">
              <!-- LOADING SPINNER -->
              <svg class="w-5 h-5 animate-spin" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" />
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z" />
              </svg>
              កំពុងវិភាគ…
            </span>

          </button>

          <!-- CLEAR BUTTON -->
          <button
            class="w-full sm:w-auto px-6 py-3 rounded-full font-semibold border border-gray-400 text-gray-700
              flex items-center justify-center gap-2 bg-white/80 backdrop-blur hover:bg-gray-100 transition active:scale-[0.98]"
            @click="handleClear">

            <!-- TRASH ICON -->
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24"
              stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
                d="M3 6h18M9 6v12m6-12v12M4 6l1 14a2 2 0 002 2h10a2 2 0 002-2l1-14" />
            </svg>

            ជម្រះ / Clear
          </button>
        </div>
      </section>

      <div class="my-8 border-t border-gray-300/40"></div>

      <!-- Result -->
      <section v-if="result" ref="resultSection"
        class="animate-fadeIn p-6 bg-white/70 backdrop-blur-lg shadow-xl rounded-2xl border border-gray-200">
        <h3 class="font-bold text-gray-800 mb-3 text-lg">លទ្ធផល / Predicted Label:</h3>

        <div class="flex flex-wrap items-center gap-3">
          <span
            class="px-4 py-2 rounded-full text-xs font-semibold text-white bg-linear-to-br from-blue-600 to-indigo-600 shadow">
            {{ result.label }}
          </span>
          <span class="text-gray-600 text-sm">
            Confidence: <strong>{{ (result.confidence * 100).toFixed(2) }}%</strong>
          </span>
        </div>

        <!-- Feedback -->
        <div class="font-khmer mt-8">
          <h4 class="font-semibold text-gray-800 mb-4">មិនត្រឹមត្រូវទេ? / Is this wrong?</h4>

          <div class="mb-4">
            <label for="correctLabel" class="block font-medium text-gray-700 mb-1">Label ត្រឹមត្រូវ</label>
            <select id="correctLabel" v-model="feedback.label"
              class="w-full border border-gray-300 rounded-xl p-3 bg-white/80 focus:ring-4 focus:ring-blue-300">
              <option value="" disabled selected>-- ជ្រើសរើស / Select --</option>
              <option value="ព័ត៌មាន / News">ព័ត៌មាន / News</option>
              <option value="កម្សាន្ត / Entertainment">កម្សាន្ត / Entertainment</option>
              <option value="កីឡា / Sports">កីឡា / Sports</option>
              <option value="អប់រំ / Education">អប់រំ / Education</option>
              <option value="ផ្សេងៗ / Other">ផ្សេងៗ / Other</option>
            </select>
          </div>

          <div class="mb-4">
            <label for="feedbackComment" class="block font-medium text-gray-700 mb-1">មតិយោបល់បន្ថែម (Optional)</label>
            <textarea id="feedbackComment" v-model="feedback.comment"
              class="w-full border border-gray-300 rounded-xl p-3 min-h-24 bg-white/70 focus:ring-4 focus:ring-blue-300"
              placeholder="បញ្ចូលមតិយោបល់របស់អ្នក... / Enter your feedback..."></textarea>
          </div>

          <button @click="handleFeedback"
            class="font-khmer px-6 py-3 rounded-full font-semibold text-white bg-linear-to-br from-green-600 to-emerald-600 shadow-lg hover:shadow-xl transition active:scale-[0.98]">
            💬 ផ្ញើមតិយោបល់ / Submit Feedback
          </button>

          <p v-if="feedbackSuccess" class="mt-4 text-green-700 font-medium font-khmer">
            ✔️ សូមអរគុណចំពោះមតិយោបល់របស់អ្នក! / Thank you for your feedback!
          </p>
        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'

const text = ref('')
const error = ref(false)
const loading = ref(false)
const result = ref(null)
const feedback = ref({ label: '', comment: '' })
const feedbackSuccess = ref(false)
const resultSection = ref(null)
const notice = ref('')

// 🔥 RUN BACKEND WAKE-UP WHEN PAGE OPENS
onMounted(async () => {
  const URL = import.meta.env.VITE_API_URL || 'https://bot-backend-v3-0.onrender.com'
  try {
    await fetch(`${URL}`, { method: 'GET' })
  } catch (e) {
    console.log('Backend sleeping...')
  }
})

async function handleClassify() {
  if (!text.value || !text.value.trim()) {
    error.value = true
    return
  }

  // Reset any previous notices
  notice.value = ''

  // If text is short (<100 chars) and mostly English (>70%), skip classification
  try {
    const letters = text.value.match(/\p{L}/gu) || []
    const latin = text.value.match(/[A-Za-z]/g) || []
    const totalLetters = letters.length
    const latinCount = latin.length
    const englishRatio = totalLetters > 0 ? latinCount / totalLetters : 0

    if (text.value.length < 100 && englishRatio >= 0.7) {
      // do nothing: skip calling the API
      notice.value = 'Skipped: text under 100 chars and primarily English (>=70%).'
      return
    }
  } catch (e) {
    // If Unicode property matching isn't supported, fall back to a simpler heuristic
    const latin = (text.value.match(/[A-Za-z]/g) || []).length
    const ascii = (text.value.replace(/\s/g, '').length) || 1
    const ratio = latin / ascii
    if (text.value.length < 100 && ratio >= 0.7) {
      notice.value = 'Skipped: text under 100 chars and primarily English (>=70%).'
      return
    }
  }

  error.value = false
  loading.value = true
  result.value = null
  feedbackSuccess.value = false

  try {

    const URL = import.meta.env.VITE_API_URL || 'https://bot-backend-v3-0.onrender.com'

    const res = await fetch(`${URL}/predict`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: text.value }),
    })

    if (!res.ok) throw new Error('network')
    const data = await res.json()
    result.value = {
      label: data.predicted_category ?? 'Unknown',
      confidence: Number(data.confidence ?? 0),
    }
  } catch (e) {
    // Fallback mock result when API is unavailable
    result.value = { label: 'ព័ត៌មាន / News', confidence: 0.85 }
  } finally {
    loading.value = false
    await nextTick()
    if (resultSection.value && resultSection.value.scrollIntoView) {
      resultSection.value.scrollIntoView({ behavior: 'smooth' })
    }
  }
}

function handleClear() {
  text.value = ''
  error.value = false
  result.value = null
  feedback.value = { label: '', comment: '' }
  feedbackSuccess.value = false
  notice.value = ''
}

async function handleFeedback() {
  if (!result.value) return

  if (!feedback.value.label) {
    alert('Please select the correct label before submitting feedback.')
    return
  }

  const feedbackMessage = `
Original text:
${text.value}

Predicted:
${result.value.label} (${(result.value.confidence * 100).toFixed(2)}%)

Correct label:
${feedback.value.label}

Comment:
${feedback.value.comment || "No comment"}
  `

  try {
    await fetch("https://gmail.corevibe.tech", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        to: "admin@corevibe.tech",
        subject: "Khmer Text Classifier Feedback",
        message: feedbackMessage
      })
    })

    feedbackSuccess.value = true
  } catch (e) {
    alert("Error sending feedback. Please try again later.")
  }

  // Reset success message after 4s
  setTimeout(() => (feedbackSuccess.value = false), 4000)
}
</script>

<style>
/* Smooth fade-in animation */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fadeIn {
  animation: fadeIn 0.4s ease-out;
}
</style>

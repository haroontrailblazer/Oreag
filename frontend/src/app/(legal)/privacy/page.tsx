import type { Metadata } from "next"
import Link from "next/link"

import { CONTACT_EMAIL, LAST_UPDATED } from "../contact"

export const metadata: Metadata = {
  title: "Privacy Policy - Oreag",
  description: "What Oreag collects, why, who processes it, and how to delete it.",
  alternates: { canonical: "/privacy" },
}

export default function PrivacyPage() {
  return (
    <>
      <h1>Privacy Policy</h1>
      <p>
        <strong>Last updated: {LAST_UPDATED}</strong>
      </p>
      <p>
        Oreag (&ldquo;we&rdquo;, &ldquo;us&rdquo;) turns documents you upload
        into a question-answering API at{" "}
        <a href="https://oreag.vercel.app">oreag.vercel.app</a>. This page
        explains what we collect, why, who handles it for us, and how to delete
        it.
      </p>

      <h2>What we collect</h2>
      <ul>
        <li>
          <strong>Account details.</strong> Your email address and password (the
          password is stored only as a hash by our authentication provider), or,
          if you sign in with Google, the name, email address and profile
          picture Google shares with us. Two-factor settings if you turn them
          on.
        </li>
        <li>
          <strong>Content you add.</strong> Documents you upload, the text we
          extract from them, the search index built from that text, memories
          you save, and the questions you ask with the answers we return.
        </li>
        <li>
          <strong>Keys you add.</strong> AI provider API keys you enter are
          stored encrypted. Oreag API keys are stored only as a hash.
        </li>
        <li>
          <strong>Usage records.</strong> For each request: time, project,
          model, token counts, cost, response time and whether a cache answered
          it.
        </li>
        <li>
          <strong>Technical data.</strong> IP addresses and request logs kept by
          our hosting providers, and the cookies that keep you signed in. We use
          no advertising or analytics trackers.
        </li>
      </ul>

      <h2>How we use it</h2>
      <p>
        Only to run Oreag: to sign you in, store and search your documents,
        answer your questions, show your usage and costs, keep the service
        secure and rate limited, and reply when you contact us. We do not sell
        your data, show ads, or use your content to train our own models.
      </p>

      <h2>Google sign-in</h2>
      <p>
        If you sign in with Google, we receive your name, email address and
        profile picture, and use them only to create and sign in to your Oreag
        account. We do not request access to your Gmail, Drive or any other
        Google data. Oreag&rsquo;s use of information received from Google APIs
        adheres to the{" "}
        <a href="https://developers.google.com/terms/api-services-user-data-policy">
          Google API Services User Data Policy
        </a>
        , including the Limited Use requirements.
      </p>

      <h2>Who processes your data</h2>
      <p>These providers handle data for us, only to run the service:</p>
      <ul>
        <li>
          <strong>Supabase</strong>: database, sign-in, file storage and the
          verification emails we send.
        </li>
        <li>
          <strong>Render</strong> runs the Oreag API, and{" "}
          <strong>Vercel</strong> hosts this website.
        </li>
        <li>
          <strong>Upstash</strong>: a short-lived cache of answers and
          conversation history.
        </li>
        <li>
          <strong>Langfuse</strong>: service monitoring. It receives each
          request&rsquo;s metadata (model, tokens, cost, timing) and the full
          question and answer text for a sample of requests.
        </li>
        <li>
          <strong>The AI providers configured for your project</strong> (for
          example OpenAI, Google Gemini or Anthropic) receive your questions and
          the matching excerpts from your documents, using the API keys you
          chose. Their own privacy policies apply to that processing.
        </li>
      </ul>

      <h2>How long we keep it</h2>
      <ul>
        <li>Account data, documents and keys: until you delete them or your account.</li>
        <li>Request logs and usage records: 90 days.</li>
        <li>Cached answers: 1 hour for exact repeats, 24 hours for similar questions.</li>
        <li>Conversation history used for follow-up questions: 24 hours.</li>
      </ul>

      <h2>Deleting your data</h2>
      <p>
        You can delete individual files and projects at any time. To delete
        everything, go to <strong>Settings &rarr; Profile &rarr; Delete account</strong>.
        That removes your account, projects, documents, keys, logs and our
        monitoring traces. Copies in our providers&rsquo; backups are removed
        when those backups expire. You can also email us to ask for deletion or
        a copy of your data.
      </p>

      <h2>Security</h2>
      <p>
        All traffic uses HTTPS. Provider keys are encrypted at rest, Oreag API
        keys are hashed, and you can turn on two-factor authentication. No
        system is perfectly secure, so please tell us if you find a problem.
      </p>

      <h2>Children</h2>
      <p>Oreag is not intended for children under 13, and we do not knowingly collect their data.</p>

      <h2>Changes</h2>
      <p>
        When this policy changes, we update the date at the top of this page.
        See also our <Link href="/terms">Terms of Service</Link>.
      </p>

      <h2>Contact</h2>
      <p>
        Questions or requests: <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>.
      </p>
    </>
  )
}

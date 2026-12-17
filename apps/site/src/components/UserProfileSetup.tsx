import { useEffect, useMemo, useState } from 'react';
import {
  ONBOARDING_QUESTIONS,
  getUserProfile,
  hasCompletedOnboarding,
  processOnboardingAnswers,
  deleteUserProfile,
  exportProfileData,
  type UserProfile,
} from '../lib/user-profile';

/**
 * First-run onboarding for taste preferences.
 *
 * Scope and limits, stated plainly because they matter:
 * - Everything is stored in this browser's localStorage. Nothing is uploaded;
 *   there is no account and no server component here.
 * - Preferences only reorder style-level suggestions. They never assert that a
 *   wine is objectively good, and they do not unlock specific bottles — the
 *   candidate set is grape varieties and appellation styles.
 * - The age gate is a self-declaration. It is not identity verification and
 *   must not be described as one.
 */

type AnswerMap = Record<string, string>;

function storageAvailable(): boolean {
  try {
    const probe = '__uwine_profile_probe__';
    localStorage.setItem(probe, '1');
    localStorage.removeItem(probe);
    return true;
  } catch {
    return false;
  }
}

export default function UserProfileSetup() {
  const [open, setOpen] = useState(false);
  const [step, setStep] = useState(0);
  const [nickname, setNickname] = useState('');
  const [answers, setAnswers] = useState<AnswerMap>({});
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [storageOk, setStorageOk] = useState(true);

  // Only the age question is mandatory; the rest can be skipped.
  const ageQuestion = useMemo(
    () => ONBOARDING_QUESTIONS.find((q) => q.id === 'confirm-age'),
    [],
  );
  const tasteQuestions = useMemo(
    () => ONBOARDING_QUESTIONS.filter((q) => q.id !== 'confirm-age'),
    [],
  );

  useEffect(() => {
    const ok = storageAvailable();
    setStorageOk(ok);
    if (!ok) return;
    try {
      const existing = getUserProfile();
      setProfile(existing);
      if (!hasCompletedOnboarding()) setOpen(true);
    } catch {
      // Corrupt payload — the lib clears it on read; treat as first run.
      setOpen(true);
    }
  }, []);

  const totalSteps = tasteQuestions.length + 1; // age + taste questions

  function selectAnswer(id: string, value: string) {
    setAnswers((prev) => ({ ...prev, [id]: value }));
    setError(null);
  }

  function finish() {
    try {
      const saved = processOnboardingAnswers(nickname.trim(), answers);
      setProfile(saved);
      setOpen(false);
      setNotice('偏好已保存到本机浏览器。');
    } catch (err) {
      setError(err instanceof Error ? err.message : '保存失败，请重试。');
    }
  }

  function next() {
    const current = step === 0 ? ageQuestion : tasteQuestions[step - 1];
    if (current?.required && !answers[current.id]) {
      setError(current.id === 'confirm-age' ? '请先确认年龄。' : '请选择一项，或点「跳过」。');
      return;
    }
    if (step + 1 >= totalSteps) finish();
    else setStep(step + 1);
  }

  function skipTaste() {
    if (step === 0) return;
    if (step + 1 >= totalSteps) finish();
    else setStep(step + 1);
  }

  function download(format: 'json' | 'csv') {
    try {
      const data = exportProfileData(format);
      const blob = new Blob([data], { type: format === 'json' ? 'application/json' : 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `uwine-profile.${format}`;
      a.click();
      URL.revokeObjectURL(url);
      setNotice(`已导出 ${format.toUpperCase()}。文件含你的偏好设置，请自行保管。`);
    } catch {
      setError('导出失败。');
    }
  }

  function resetAll() {
    deleteUserProfile();
    setProfile(null);
    setAnswers({});
    setNickname('');
    setStep(0);
    setOpen(true);
    setNotice(null);
  }

  if (!storageOk) {
    return (
      <section className="rounded-lg border border-sun/40 bg-ivory/60 p-4 text-sm text-ink/80">
        <p className="font-semibold text-ink">无法使用本地存储</p>
        <p className="mt-1">
          浏览器阻止了 localStorage（可能是隐私模式）。偏好设置需要它才能保存，
          因此本次浏览期间不会记住你的选择。
        </p>
      </section>
    );
  }

  if (!open && profile) {
    return (
      <section className="rounded-lg border border-vine/25 bg-white p-4" aria-label="我的口味档案">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-sm font-semibold text-ink">我的口味档案</h2>
            <p className="mt-0.5 text-xs text-ink/80">
              {profile.nickname ? `${profile.nickname} · ` : ''}
              仅存本机浏览器，未上传。
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => setOpen(true)}
              className="rounded border border-vine/40 px-3 py-1.5 text-xs font-medium text-vine-dark hover:bg-vine/10"
            >
              修改偏好
            </button>
            <button
              type="button"
              onClick={() => download('json')}
              className="rounded border border-ink/20 px-3 py-1.5 text-xs text-ink/80 hover:bg-ink/5"
            >
              导出 JSON
            </button>
            <button
              type="button"
              onClick={resetAll}
              className="rounded border border-ink/20 px-3 py-1.5 text-xs text-ink/80 hover:bg-ink/5"
            >
              清除
            </button>
          </div>
        </div>
        {notice && (
          <p role="status" className="mt-2 text-xs text-vine-dark">{notice}</p>
        )}
      </section>
    );
  }

  const current = step === 0 ? ageQuestion : tasteQuestions[step - 1];
  if (!current) return null;

  const isAgeStep = step === 0;

  return (
    <section
      className="rounded-lg border border-vine/30 bg-white p-5"
      aria-label="口味偏好设置"
    >
      <div className="flex items-baseline justify-between gap-3">
        <h2 className="text-base font-semibold text-ink">
          {isAgeStep ? '先确认一下' : '你的口味偏好'}
        </h2>
        <span className="text-xs tabular-nums text-ink/80">
          {step + 1} / {totalSteps}
        </span>
      </div>

      {/* Progress is decorative; the numeric label above carries the real state. */}
      <div className="mt-2 h-1 w-full rounded bg-ink/10" aria-hidden="true">
        <div
          className="h-1 rounded bg-vine transition-all"
          style={{ width: `${((step + 1) / totalSteps) * 100}%` }}
        />
      </div>

      {isAgeStep ? (
        <>
          <p className="mt-4 text-sm text-ink/85">{current.question}</p>
          <div className="mt-3 flex flex-col gap-2">
            {current.options?.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => selectAnswer(current.id, opt.value)}
                aria-pressed={answers[current.id] === opt.value}
                className={
                  answers[current.id] === opt.value
                    ? 'rounded border-2 border-vine bg-vine/10 px-3 py-2 text-left text-sm font-medium text-vine-dark'
                    : 'rounded border border-ink/20 px-3 py-2 text-left text-sm text-ink/85 hover:border-vine/40'
                }
              >
                {opt.label}
              </button>
            ))}
          </div>
          <p className="mt-3 text-xs leading-relaxed text-ink/80">
            这是自我声明，不做身份核验。未成年人不应饮酒——uWine 不提供面向未成年人的饮酒建议。
          </p>
        </>
      ) : (
        <>
          {step === 1 && (
            <label className="mt-4 block text-sm">
              <span className="text-ink/85">怎么称呼你？（可留空）</span>
              <input
                type="text"
                value={nickname}
                onChange={(e) => setNickname(e.target.value)}
                maxLength={40}
                placeholder="例如：小林"
                className="mt-1.5 w-full rounded border border-ink/25 px-3 py-2 text-sm text-ink focus:border-vine focus:outline-none focus:ring-1 focus:ring-vine"
              />
            </label>
          )}

          <p className="mt-4 text-sm text-ink/85">{current.question}</p>
          <div className="mt-3 flex flex-col gap-2">
            {current.options?.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onClick={() => selectAnswer(current.id, opt.value)}
                aria-pressed={answers[current.id] === opt.value}
                className={
                  answers[current.id] === opt.value
                    ? 'rounded border-2 border-vine bg-vine/10 px-3 py-2 text-left text-sm font-medium text-vine-dark'
                    : 'rounded border border-ink/20 px-3 py-2 text-left text-sm text-ink/85 hover:border-vine/40'
                }
              >
                {opt.label}
              </button>
            ))}
          </div>
        </>
      )}

      {error && (
        <p role="alert" className="mt-3 text-sm text-sun-dark">{error}</p>
      )}

      <div className="mt-5 flex flex-wrap gap-2">
        {step > 0 && (
          <button
            type="button"
            onClick={() => setStep(step - 1)}
            className="rounded border border-ink/20 px-4 py-2 text-sm text-ink/80 hover:bg-ink/5"
          >
            上一步
          </button>
        )}
        <button
          type="button"
          onClick={next}
          className="rounded bg-vine px-4 py-2 text-sm font-semibold text-white hover:bg-vine-dark"
        >
          {step + 1 >= totalSteps ? '完成' : '下一步'}
        </button>
        {!isAgeStep && (
          <button
            type="button"
            onClick={skipTaste}
            className="rounded px-3 py-2 text-sm text-ink/80 underline underline-offset-4 hover:text-ink"
          >
            跳过这题
          </button>
        )}
      </div>

      <p className="mt-4 border-t border-ink/10 pt-3 text-xs leading-relaxed text-ink/80">
        这些偏好只用于调整<strong className="font-semibold">风格层面</strong>的推荐排序
        （例如更靠前的轻盈酒款），不构成对任何具体瓶装酒的评分或保证。
        数据留在本机浏览器，清除浏览器数据即消失；需要保留请先导出。
      </p>
    </section>
  );
}
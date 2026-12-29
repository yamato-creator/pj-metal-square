import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

// 2026/12/28 約款ページと共用（docPath の Markdown を表示）
export const MarkdownDocPage: React.FC<{ docPath: string; label: string }> = ({ docPath, label }) => {
  const [content, setContent] = useState<string>('');
  const [error, setError] = useState<string>('');

  useEffect(() => {
    fetch(docPath)
      .then((res) => {
        if (!res.ok) throw new Error(`${label}を取得できませんでした`);
        return res.text();
      })
      .then(setContent)
      .catch((e) => setError(e.message));
  }, [docPath, label]);

  return (
    <div className="py-8">
      <div className="max-w-3xl mx-auto px-4">
        <div className="bg-white rounded shadow p-6 sm:p-10">
          {error ? (
            <p className="text-red-600">{error}</p>
          ) : (
            <pre className="whitespace-pre-wrap break-words font-sans text-sm sm:text-base leading-relaxed text-gray-800">
              {content}
            </pre>
          )}
          <div className="mt-8 flex flex-wrap gap-4">
            <Link
              to="/account-settings"
              className="px-4 py-2 bg-emerald-600 text-white rounded hover:bg-emerald-700 no-underline"
            >
              アカウント設定に戻る
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

const PrivacyPolicy: React.FC = () => <MarkdownDocPage docPath="/privacy-policy.md" label="プライバシーポリシー" />;
export const Terms: React.FC = () => <MarkdownDocPage docPath="/terms.md" label="利用規約" />;

export default PrivacyPolicy;

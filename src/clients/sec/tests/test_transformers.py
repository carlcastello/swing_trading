from unittest import TestCase

from ..transformers import sec_submission_to_announcement_text


class SecSubmissionTransformerTest(TestCase):
    def test_extracts_ex_99_announcement_documents(self):
        submission = """
            <DOCUMENT>
            <TYPE>8-K
            <TEXT><html><body>Cover filing</body></html></TEXT>
            </DOCUMENT>
            <DOCUMENT>
            <TYPE>EX-99.1
            <TEXT><html><body><h1>Company update</h1><p>Details</p></body></html></TEXT>
            </DOCUMENT>
        """

        result = sec_submission_to_announcement_text(submission)

        self.assertEqual(result, "Company update\nDetails")

    def test_returns_none_when_submission_has_no_announcement_exhibit(self):
        submission = "<DOCUMENT><TYPE>8-K<TEXT>Cover filing</TEXT></DOCUMENT>"

        self.assertIsNone(sec_submission_to_announcement_text(submission))

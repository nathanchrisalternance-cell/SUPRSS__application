import { Link } from "react-router-dom";
import { MailCheck, ArrowLeft } from "lucide-react";

function ResetLinkSentPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md bg-white shadow-xl rounded-2xl p-8 text-center">
        {/* Icône */}
        <div className="flex justify-center mb-4">
          <MailCheck className="h-16 w-16 text-blue-700" />
        </div>

        {/* Titre */}
        <h2 className="text-2xl font-bold text-blue-900 mb-2">
          Lien envoyé ✅
        </h2>

        {/* Message */}
        <p className="text-gray-600 mb-6">
          Un lien de réinitialisation a été envoyé à votre adresse e-mail.  
          Veuillez vérifier votre boîte de réception (ainsi que vos spams).
        </p>

        {/* Bouton retour connexion */}
        <Link
          to="/signin"
          className="inline-flex items-center px-6 py-3 bg-gradient-to-r from-blue-800 to-blue-900 hover:from-blue-900 hover:to-blue-800 text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-[1.02]"
        >
          <ArrowLeft className="mr-2 h-4 w-4" />
          Retour à la connexion
        </Link>
      </div>
    </div>
  );
}

export default ResetLinkSentPage;
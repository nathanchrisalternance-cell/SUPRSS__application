import { useState } from "react";
import { Link } from "react-router-dom";
import { Mail, ArrowRight, ArrowLeft } from "lucide-react";

function ForgotPasswordPage() {
  const [email, setEmail] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log("Demande de réinitialisation envoyée pour :", email);
    // Ici tu pourras appeler ton API de reset password
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md bg-white shadow-xl rounded-2xl p-8">
        <h2 className="text-3xl font-bold text-center text-blue-900 mb-2">
          Mot de passe oublié
        </h2>
        <p className="text-center text-gray-600 mb-6">
          Saisissez votre adresse e-mail pour recevoir un lien de réinitialisation.
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Champ email */}
          <div className="relative">
            <Mail className="absolute left-3 top-3 h-5 w-5 text-blue-600" />
            <input
              type="email"
              placeholder="Votre adresse e-mail"
              className="w-full pl-10 pr-4 py-3 border border-blue-200 rounded-lg focus:ring-2 focus:ring-blue-600 focus:border-blue-600 outline-none"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          {/* Bouton envoi */}
          <button
            type="submit"
            className="w-full flex items-center justify-center py-3 px-4 bg-gradient-to-r from-blue-800 to-blue-900 hover:from-blue-900 hover:to-blue-800 text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-[1.02]"
          >
            Envoyer le lien
            <ArrowRight className="ml-2 h-4 w-4" />
          </button>
        </form>

        {/* Retour à la connexion */}
        <p className="mt-6 text-center text-sm text-gray-600">
          <Link
            to="/signin"
            className="flex items-center justify-center text-blue-700 hover:text-blue-600 font-semibold"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Retour à la connexion
          </Link>
        </p>
      </div>
    </div>
  );
}

export default ForgotPasswordPage;
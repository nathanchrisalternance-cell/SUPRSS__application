import React, { useState } from "react";
import { Eye, EyeOff, Mail, Lock, ArrowRight } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import api, { auth } from "@/api"; // Import centralized API service

const SignInPage = () => {
  const [showPassword, setShowPassword] = useState(false);
  const [formData, setFormData] = useState({
    email: "",
    password: "",
  });
  const [errors, setErrors] = useState({});
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate(); // Hook pour la redirection

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
    setErrors({ ...errors, [e.target.name]: null });
  };

  const validateForm = () => {
    const newErrors = {};
    if (!formData.email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = "Veuillez entrer une adresse email valide";
    }
    if (!formData.password) {
      newErrors.password = "Le mot de passe est requis";
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setSuccess(false);
    setLoading(true);

    if (!validateForm()) {
      setLoading(false);
      return;
    }

    try {
      // Use centralized API service instead of direct Axios call
      const response = await auth.loginUser(api)(formData);
      console.log("Réponse du backend :", response);
      
      setSuccess(true);
      // Rediriger vers le tableau de bord après un court délai
      setTimeout(() => {
        navigate("/");
      }, 1000);
    } catch (err) {
      const backendErrors = {};
      if (err.response?.data) {
        const errorData = err.response.data.detail || err.response.data;
        Object.keys(errorData).forEach((key) => {
          backendErrors[key] = errorData[key][0] || errorData[key];
        });
      } else {
        backendErrors.general = "Erreur lors de la connexion. Veuillez réessayer.";
      }
      setErrors(backendErrors);
    } finally {
      setLoading(false);
    }
  };

  const Logo = () => (
    <div className="flex items-center justify-center mb-8">
      <div className="bg-gradient-to-r from-blue-800 to-blue-900 p-3 rounded-xl">
        <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center">
          <span className="text-blue-800 font-bold text-lg">S</span>
        </div>
      </div>
      <div className="ml-3">
        <h1 className="text-2xl font-bold text-gray-900">SUPRSS</h1>
        <p className="text-sm text-gray-500">InfoFlux Pro</p>
      </div>
    </div>
  );

  const SocialButton = ({ provider, logoSrc }) => (
    <button
      type="button"
      className="flex items-center justify-center w-full py-3 px-4 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors duration-200"
    >
      <img src={logoSrc} alt={provider} className="w-5 h-5 mr-3" />
      <span className="text-sm font-medium text-gray-700">
        Continuer avec {provider}
      </span>
    </button>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 flex items-center justify-center px-4 py-12">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <Logo />

          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-gray-900 mb-2">Connexion</h2>
            <p className="text-gray-600">Accédez à votre compte SUPRSS</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Mail className="h-5 w-5 text-gray-400" />
              </div>
              <input
                type="email"
                name="email"
                value={formData.email}
                onChange={handleInputChange}
                className={`block w-full pl-10 pr-3 py-3 border ${
                  errors.email ? "border-red-500" : "border-gray-300"
                } rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-700 focus:border-transparent placeholder-gray-500 text-gray-900 bg-white`}
                placeholder="Adresse e-mail"
                required
              />
              {errors.email && <p className="text-red-600 text-sm mt-1">{errors.email}</p>}
            </div>

            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Lock className="h-5 w-5 text-gray-400" />
              </div>
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                value={formData.password}
                onChange={handleInputChange}
                className={`block w-full pl-10 pr-10 py-3 border ${
                  errors.password ? "border-red-500" : "border-gray-300"
                } rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-700 focus:border-transparent placeholder-gray-500 text-gray-900 bg-white`}
                placeholder="Mot de passe"
                required
              />
              <button
                type="button"
                className="absolute inset-y-0 right-0 pr-3 flex items-center"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? (
                  <EyeOff className="h-5 w-5 text-gray-400 hover:text-gray-600" />
                ) : (
                  <Eye className="h-5 w-5 text-gray-400 hover:text-gray-600" />
                )}
              </button>
              {errors.password && <p className="text-red-600 text-sm mt-1">{errors.password}</p>}
            </div>

            <div className="flex justify-between items-center">
              <label className="flex items-center text-sm text-gray-600">
                <input
                  type="checkbox"
                  className="h-4 w-4 text-blue-700 border-gray-300 rounded mr-2"
                />
                Se souvenir de moi
              </label>
              <Link
                to="/forgot"
                className="text-sm text-blue-700 hover:text-blue-600 font-medium"
              >
                Mot de passe oublié ?
              </Link>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center py-3 px-4 bg-gradient-to-r from-blue-800 to-blue-900 hover:from-blue-900 hover:to-blue-800 text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Connexion en cours...
                </>
              ) : (
                <>
                  Se connecter
                  <ArrowRight className="ml-2 h-4 w-4" />
                </>
              )}
            </button>
          </form>

          <div className="relative my-6">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-gray-300"></div>
            </div>
            <div className="relative flex justify-center text-sm">
              <span className="px-2 bg-white text-gray-500">ou</span>
            </div>
          </div>

          <div className="space-y-4">
            <button
              type="button"
              className="flex items-center justify-center w-full py-3 px-4 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <img
                src="https://developers.google.com/identity/images/g-logo.png"
                alt="Google"
                className="w-5 h-5 mr-3"
              />
              <span className="text-sm font-medium text-gray-700">
                Continuer avec Google
              </span>
            </button>
            <button
              type="button"
              className="flex items-center justify-center w-full py-3 px-4 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <img
                src="https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png"
                alt="GitHub"
                className="w-5 h-5 mr-3"
              />
              <span className="text-sm font-medium text-gray-700">
                Continuer avec GitHub
              </span>
            </button>
          </div>

          <p className="mt-6 text-center text-sm text-gray-600">
            Pas encore de compte?{" "}
            <Link
              to="/signUp"
              className="text-blue-700 hover:text-blue-600 font-semibold"
            >
              S'inscrire
            </Link>
          </p>
          {errors.general && <p className="text-red-600 text-sm mt-2">{errors.general}</p>}
          {success && <p className="text-green-600 text-sm mt-2">Connexion réussie ! Redirection vers le dashboard...</p>}
        </div>
      </div>
    </div>
  );
};

export default SignInPage;
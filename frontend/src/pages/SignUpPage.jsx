import React, { useState, useCallback } from "react";
import { Eye, EyeOff, Mail, Lock, User, ArrowRight, Phone } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import api, { auth } from "../api"; // Import api along with auth

// InputField component
const InputField = ({ icon: Icon, type, name, placeholder, value, onChange, error, required = false }) => (
  <div className="relative">
    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
      <Icon className="h-5 w-5 text-gray-400" />
    </div>
    <input
      type={type}
      name={name}
      value={value}
      onChange={onChange}
      className={`block w-full pl-10 pr-3 py-3 border ${
        error ? "border-red-500" : "border-gray-300"
      } rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-700 focus:border-transparent placeholder-gray-500 text-gray-900 bg-white`}
      placeholder={placeholder}
      required={required}
      autoComplete="off"
    />
    {error && <p className="text-red-600 text-sm mt-1">{error}</p>}
  </div>
);

// PasswordField component
const PasswordField = ({ name, placeholder, value, onChange, showPassword, togglePassword, error, required = false }) => (
  <div className="relative">
    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
      <Lock className="h-5 w-5 text-gray-400" />
    </div>
    <input
      type={showPassword ? "text" : "password"}
      name={name}
      value={value}
      onChange={onChange}
      className={`block w-full pl-10 pr-10 py-3 border ${
        error ? "border-red-500" : "border-gray-300"
      } rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-700 focus:border-transparent placeholder-gray-500 text-gray-900 bg-white`}
      placeholder={placeholder}
      required={required}
      autoComplete="off"
    />
    <button
      type="button"
      className="absolute inset-y-0 right-0 pr-3 flex items-center"
      onClick={togglePassword}
    >
      {showPassword ? (
        <EyeOff className="h-5 w-5 text-gray-400 hover:text-gray-600" />
      ) : (
        <Eye className="h-5 w-5 text-gray-400 hover:text-gray-600" />
      )}
    </button>
    {error && <p className="text-red-600 text-sm mt-1">{error}</p>}
  </div>
);

// Logo component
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

const SignUpPage = () => {
  const [showPassword, setShowPassword] = useState(false);
  const [formData, setFormData] = useState({
    username: "",
    email: "",
    password: "",
    confirmPassword: "",
    firstName: "",
    lastName: "",
    bio: "",
    phone: "",
  });
  const [errors, setErrors] = useState({});
  const [success, setSuccess] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate(); // Add navigation hook

  // Client-side validation based on Swagger spec
  const validateForm = () => {
    const newErrors = {};

    // Username: required, alphanumeric + underscore, 1-150 chars
    if (!formData.username) {
      newErrors.username = "Le nom d'utilisateur est requis";
    } else if (!/^[a-zA-Z0-9_]+$/.test(formData.username)) {
      newErrors.username = "Le nom d'utilisateur ne peut contenir que des lettres, chiffres et underscores";
    } else if (formData.username.length > 150) {
      newErrors.username = "Le nom d'utilisateur ne peut pas dépasser 150 caractères";
    }

    // Email: required, valid email format, 1-254 chars
    if (!formData.email) {
      newErrors.email = "L'adresse email est requise";
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      newErrors.email = "Veuillez entrer une adresse email valide";
    } else if (formData.email.length > 254) {
      newErrors.email = "L'adresse email ne peut pas dépasser 254 caractères";
    }

    // First Name: optional, max 150 chars
    if (formData.firstName.length > 150) {
      newErrors.firstName = "Le prénom ne peut pas dépasser 150 caractères";
    }

    // Last Name: optional, max 150 chars
    if (formData.lastName.length > 150) {
      newErrors.lastName = "Le nom ne peut pas dépasser 150 caractères";
    }

    // Phone: optional, max 20 chars
    if (formData.phone.length > 20) {
      newErrors.phone = "Le numéro de téléphone ne peut pas dépasser 20 caractères";
    }

    // Password: required, min 8 chars
    if (!formData.password) {
      newErrors.password = "Le mot de passe est requis";
    } else if (formData.password.length < 8) {
      newErrors.password = "Le mot de passe doit contenir au moins 8 caractères";
    }

    // Confirm Password: required, must match password
    if (!formData.confirmPassword) {
      newErrors.confirmPassword = "La confirmation du mot de passe est requise";
    } else if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = "Les mots de passe ne correspondent pas";
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Memoized input change handler
  const handleInputChange = useCallback((e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
    // Clear error for the field when user starts typing
    setErrors((prev) => ({ ...prev, [name]: null }));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrors({});
    setSuccess(false);
    setLoading(true);

    // Run client-side validation
    if (!validateForm()) {
      setLoading(false);
      return;
    }

    const userPayload = {
      username: formData.username,
      email: formData.email,
      first_name: formData.firstName,
      last_name: formData.lastName,
      password: formData.password,
      password_confirm: formData.confirmPassword,
      bio: formData.bio,
      phone: formData.phone,
    };

    try {
      await auth.registerUser(api)(userPayload); // Pass api instance
      setSuccess(true);
      // Réinitialiser les champs après une inscription réussie
      setFormData({
        username: "",
        email: "",
        password: "",
        confirmPassword: "",
        firstName: "",
        lastName: "",
        bio: "",
        phone: "",
      });
      
      // Rediriger vers le dashboard après un court délai
      setTimeout(() => {
        navigate("/");
      }, 2000);
    } catch (err) {
      // Handle backend errors
      const backendErrors = {};
      if (err.response?.data) {
        const { data } = err.response;
        // Handle errors in formats like { "username": ["error"], "email": ["error"] }
        // or { "detail": { "username": ["error"], "email": ["error"] } }
        const errorData = data.detail || data;
        Object.keys(errorData).forEach((key) => {
          if (Array.isArray(errorData[key])) {
            backendErrors[key] = errorData[key][0]; // Take first error message
          } else {
            backendErrors[key] = errorData[key];
          }
        });
        setErrors(backendErrors);
      } else {
        setErrors({ general: err.message || "Erreur lors de l'inscription" });
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100 flex items-center justify-center px-4 py-12">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-2xl shadow-xl p-8">
          <Logo />

          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-gray-900 mb-2">Inscription</h2>
            <p className="text-gray-600">Créez votre compte SUPRSS</p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <InputField
              icon={User}
              type="text"
              name="username"
              placeholder="Nom d'utilisateur"
              value={formData.username}
              onChange={handleInputChange}
              error={errors.username}
              required
            />
            <InputField
              icon={User}
              type="text"
              name="firstName"
              placeholder="Prénom"
              value={formData.firstName}
              onChange={handleInputChange}
              error={errors.firstName}
              required
            />
            <InputField
              icon={User}
              type="text"
              name="lastName"
              placeholder="Nom"
              value={formData.lastName}
              onChange={handleInputChange}
              error={errors.lastName}
              required
            />
            <InputField
              icon={Mail}
              type="email"
              name="email"
              placeholder="Adresse e-mail"
              value={formData.email}
              onChange={handleInputChange}
              error={errors.email}
              required
            />
            <InputField
              icon={Phone}
              type="text"
              name="phone"
              placeholder="Numéro de téléphone"
              value={formData.phone}
              onChange={handleInputChange}
              error={errors.phone}
              required
            />
            <InputField
              icon={User}
              type="text"
              name="bio"
              placeholder="Biographie"
              value={formData.bio}
              onChange={handleInputChange}
              error={errors.bio}
            />
            <PasswordField
              name="password"
              placeholder="Mot de passe"
              value={formData.password}
              onChange={handleInputChange}
              showPassword={showPassword}
              togglePassword={() => setShowPassword(!showPassword)}
              error={errors.password}
              required
            />
            <PasswordField
              name="confirmPassword"
              placeholder="Confirmer le mot de passe"
              value={formData.confirmPassword}
              onChange={handleInputChange}
              showPassword={showPassword}
              togglePassword={() => setShowPassword(!showPassword)}
              error={errors.confirmPassword}
              required
            />

            {errors.general && <p className="text-red-600 text-sm">{errors.general}</p>}
            {success && (
              <p className="text-green-600 text-sm">
                Inscription réussie 🎉 Redirection vers le dashboard...
              </p>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full flex items-center justify-center py-3 px-4 bg-gradient-to-r from-blue-800 to-blue-900 hover:from-blue-900 hover:to-blue-800 text-white font-semibold rounded-lg transition-all duration-200 transform hover:scale-[1.02] disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Création du compte...
                </>
              ) : (
                <>
                  Créer mon compte
                  <ArrowRight className="ml-2 h-4 w-4" />
                </>
              )}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-gray-600">
            Déjà un compte ?{" "}
            <Link to="/signin" className="text-blue-700 hover:text-blue-600 font-semibold">
              Se connecter
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default SignUpPage;
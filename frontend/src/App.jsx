import { BrowserRouter, Routes, Route } from "react-router-dom";
import { SupRssProvider } from "./context/SupRssContext";
import DashboardLayout from "./layouts/DashboardLayout";
import DashboardHome from "./pages/DashboardHome";
import SignInPage from "./pages/SignInPage";
import SignUpPage from "./pages/SignUpPage";
import AccountSettingsPage from "./pages/AccountSettingsPage";
import ImportExport from "./pages/ImportExport";
import ForgotPasswordPage from "./pages/ForgotPasswordPage";
import ResetLinkSentPage from "./pages/ResetLinkSentPage";
import Chat from "./pages/Chat";
import ForumDiscussion from "./pages/ForumDiscussion";
import ArticlesList from "./pages/ArticleManagement";
import FluxPage from "./pages/Feed";
import Collection from "./pages/Collection";
import Category from "./pages/FeedCategory";

export default function App() {
  return (
    <SupRssProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<DashboardLayout />}>
            <Route index element={<DashboardHome />} />
             <Route path="settings" element={<AccountSettingsPage />} />
             <Route path="import-export" element={<ImportExport />} />
              <Route path="discussions" element={<Chat />} />
               <Route path="shared" element={<ForumDiscussion />} />
               <Route path="article" element={<ArticlesList />} />
             <Route path="fluxPage" element={<FluxPage />} />
             <Route path="collection" element={<Collection />} />
              <Route path="category" element={<Category />} />
          </Route>
          <Route path="/signIn" element={<SignInPage />} />
          <Route path="/signUp" element={<SignUpPage />} />
          <Route path="/forgot" element={<ForgotPasswordPage />} />
            <Route path="/reset-link-sent" element={<ResetLinkSentPage />} />

        </Routes>
      </BrowserRouter>
    </SupRssProvider>
  );
}
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../features/speech/speech_practice_screen.dart';
import '../../features/writing/writing_practice_screen.dart';
import '../../features/listening/listening_practice_screen.dart';
import '../../features/games/games_and_challenges_screen.dart';
import '../../features/profile/profile_screen.dart';
import '../../features/onboarding/screens/onboarding_flow.dart';

import '../providers/auth_provider.dart';
export '../providers/auth_provider.dart' show authStateProvider;

// Simple router provider
final currentRouteProvider = StateProvider<String>((ref) => '/splash');

class AppRouter extends ConsumerWidget {
  const AppRouter({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final auth = ref.watch(authStateProvider);
    if (auth.isInitializing) return const SplashScreen();
    if (!auth.isAuthenticated) return const LoginScreen();
    return Navigator(
      key: ValueKey(auth.user!.id),
      onGenerateRoute: (_) =>
          MaterialPageRoute(builder: (_) => const HomeScreen()),
    );
  }
}

// Splash Screen
class SplashScreen extends ConsumerStatefulWidget {
  const SplashScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends ConsumerState<SplashScreen> {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.blue,
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              Icons.language,
              size: 100,
              color: Colors.white,
            ),
            const SizedBox(height: 24),
            Text(
              'Language Learning',
              style: TextStyle(
                color: Colors.white,
                fontSize: 28,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 48),
            const CircularProgressIndicator(
              valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
            ),
          ],
        ),
      ),
    );
  }
}

// Onboarding Screen - Uses the comprehensive 3-step onboarding flow
class OnboardingScreen extends ConsumerWidget {
  const OnboardingScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return OnboardingFlow(
      onComplete: () {
        // After completing onboarding, go to home
        ref.read(currentRouteProvider.notifier).state = '/home';
      },
    );
  }
}

// Login Screen
class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  bool _registering = false;
  final _languageController = TextEditingController(text: 'en');

  @override
  void dispose() {
    _languageController.dispose();
    _emailController.dispose();
    _passwordController.dispose();
    super.dispose();
  }

  Future<void> _login() async {
    final auth = ref.read(authStateProvider.notifier);
    if (_registering) {
      await auth.register(
          email: _emailController.text.trim(),
          password: _passwordController.text,
          nativeLanguage: _languageController.text.trim());
    } else {
      await auth.login(
          email: _emailController.text.trim(),
          password: _passwordController.text);
    }
  }

  @override
  Widget build(BuildContext context) {
    final auth = ref.watch(authStateProvider);
    final _isLoading = auth.isLoading;
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const SizedBox(height: 48),
              Text(
                _registering ? 'Create Account' : 'Welcome Back!',
                style: TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 8),
              Text(
                _registering
                    ? 'Register to start learning'
                    : 'Sign in to continue learning',
                style: TextStyle(
                  fontSize: 16,
                  color: Colors.grey[600],
                ),
              ),
              const SizedBox(height: 48),
              TextField(
                controller: _emailController,
                decoration: InputDecoration(
                  labelText: 'Email',
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  prefixIcon: const Icon(Icons.email_outlined),
                ),
                keyboardType: TextInputType.emailAddress,
              ),
              const SizedBox(height: 16),
              TextField(
                controller: _passwordController,
                decoration: InputDecoration(
                  labelText: 'Password',
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  prefixIcon: const Icon(Icons.lock_outline),
                ),
                obscureText: true,
              ),
              if (_registering)
                TextField(
                    controller: _languageController,
                    decoration: const InputDecoration(
                        labelText: 'Native language code (e.g. en)')),
              if (auth.error != null)
                Padding(
                    padding: const EdgeInsets.symmetric(vertical: 12),
                    child: Text(auth.error!,
                        style: const TextStyle(color: Colors.red))),
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  onPressed: _isLoading ? null : _login,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue,
                    foregroundColor: Colors.white,
                  ),
                  child: _isLoading
                      ? const SizedBox(
                          height: 24,
                          width: 24,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                            valueColor:
                                AlwaysStoppedAnimation<Color>(Colors.white),
                          ),
                        )
                      : Text(
                          _registering ? 'Create Account' : 'Sign In',
                          style: TextStyle(
                              fontSize: 18, fontWeight: FontWeight.w600),
                        ),
                ),
              ),
              const SizedBox(height: 16),
              Center(
                child: TextButton(
                  onPressed: _isLoading
                      ? null
                      : () => setState(() => _registering = !_registering),
                  child: Text(_registering
                      ? 'Already have an account? Sign In'
                      : 'Create an account'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// Home Screen with Bottom Navigation
class HomeScreen extends ConsumerStatefulWidget {
  const HomeScreen({Key? key}) : super(key: key);

  @override
  ConsumerState<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends ConsumerState<HomeScreen> {
  int _selectedIndex = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Language Learning'), actions: [
        IconButton(
            tooltip: 'Sign out',
            icon: const Icon(Icons.logout),
            onPressed: () => ref.read(authStateProvider.notifier).logout()),
      ]),
      body: IndexedStack(
        index: _selectedIndex,
        children: const [
          DashboardTab(),
          LessonsTab(),
          PracticeTab(),
          ProfileTab(),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _selectedIndex,
        onDestinationSelected: (index) {
          setState(() => _selectedIndex = index);
        },
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.book_outlined),
            selectedIcon: Icon(Icons.book),
            label: 'Lessons',
          ),
          NavigationDestination(
            icon: Icon(Icons.mic_outlined),
            selectedIcon: Icon(Icons.mic),
            label: 'Practice',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
      ),
    );
  }
}

// Dashboard Tab
class DashboardTab extends StatelessWidget {
  const DashboardTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard'),
        actions: [
          IconButton(
            icon: const Icon(Icons.notifications_outlined),
            onPressed: () {},
          ),
        ],
      ),
      body: const Center(
        child: Text('Dashboard Content', style: TextStyle(fontSize: 24)),
      ),
    );
  }
}

// Lessons Tab
class LessonsTab extends StatelessWidget {
  const LessonsTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Lessons'),
      ),
      body: const Center(
        child: Text('Lessons Content', style: TextStyle(fontSize: 24)),
      ),
    );
  }
}

// Practice Tab
class PracticeTab extends StatelessWidget {
  const PracticeTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Practice'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          _buildPracticeCard(
            context,
            'Speaking Practice',
            'Practice pronunciation with AI',
            Icons.mic,
            Colors.blue,
          ),
          const SizedBox(height: 12),
          _buildPracticeCard(
            context,
            'Writing Practice',
            'Improve your writing skills',
            Icons.edit,
            Colors.green,
          ),
          const SizedBox(height: 12),
          _buildPracticeCard(
            context,
            'Listening Practice',
            'Train your ear',
            Icons.headphones,
            Colors.purple,
          ),
          const SizedBox(height: 12),
          _buildPracticeCard(
            context,
            'Games & Challenges',
            'Learn through fun activities',
            Icons.games,
            Colors.orange,
          ),
        ],
      ),
    );
  }

  Widget _buildPracticeCard(
    BuildContext context,
    String title,
    String subtitle,
    IconData icon,
    Color color,
  ) {
    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.all(16),
        leading: Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: color.withOpacity(0.2),
            borderRadius: BorderRadius.circular(12),
          ),
          child: Icon(icon, color: color, size: 28),
        ),
        title: Text(
          title,
          style: const TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Text(subtitle),
        trailing: const Icon(Icons.arrow_forward_ios, size: 16),
        onTap: () {
          if (title == 'Speaking Practice') {
            Navigator.of(context).push(
              MaterialPageRoute(
                builder: (context) => const SpeechPracticeScreen(),
              ),
            );
          } else if (title == 'Writing Practice') {
            Navigator.of(context).push(
              MaterialPageRoute(
                builder: (context) => const WritingPracticeScreen(),
              ),
            );
          } else if (title == 'Listening Practice') {
            Navigator.of(context).push(
              MaterialPageRoute(
                builder: (context) => const ListeningPracticeScreen(),
              ),
            );
          } else if (title == 'Games & Challenges') {
            Navigator.of(context).push(
              MaterialPageRoute(
                builder: (context) => const GamesAndChallengesScreen(),
              ),
            );
          }
        },
      ),
    );
  }
}

// Profile Tab
class ProfileTab extends ConsumerWidget {
  const ProfileTab({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return const ProfileScreen();
  }
}

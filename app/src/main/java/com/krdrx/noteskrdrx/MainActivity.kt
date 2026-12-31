package com.krdrx.noteskrdrx

import android.os.Bundle
import androidx.activity.compose.setContent
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.fragment.app.FragmentActivity
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.ProcessLifecycleOwner
import androidx.lifecycle.viewmodel.compose.viewModel
import com.krdrx.noteskrdrx.ui.screens.NotesAppRoot
import com.krdrx.noteskrdrx.ui.theme.NotesKrdrxTheme
import com.krdrx.noteskrdrx.ui.viewmodel.NotesViewModel

class MainActivity : FragmentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val viewModel: NotesViewModel = viewModel()
            val isDark by viewModel.isDarkTheme.collectAsState()

            androidx.compose.runtime.DisposableEffect(Unit) {
                val observer = LifecycleEventObserver { _, event ->
                    if (event == Lifecycle.Event.ON_STOP) {
                        viewModel.lockAppIfEnabled()
                    }
                }
                ProcessLifecycleOwner.get().lifecycle.addObserver(observer)
                onDispose {
                    ProcessLifecycleOwner.get().lifecycle.removeObserver(observer)
                }
            }

            NotesKrdrxTheme(darkTheme = isDark) {
                NotesAppRoot(viewModel = viewModel)
            }
        }
    }
}
